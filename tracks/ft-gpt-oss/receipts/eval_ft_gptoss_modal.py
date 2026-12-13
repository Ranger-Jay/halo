#!/usr/bin/env python3
"""Base vs Wave0-fix trained greedy eval, 356 prompts x2, Modal. Credits only.
Prompts staged at /mnt/halo/wave0fix1955/prompts.jsonl (sha 41939895...).
Adapter tracks load Peft in-place; merged tracks (gpt-oss/nemotron if
checkpoint holds full weights) load checkpoint as model for trained arm.
"""
import hashlib, json, os
from pathlib import Path
import modal
app = modal.App("halo-wave0fix-ft1955-eval")
image = (modal.Image.from_registry("public.ecr.aws/whitecircle/halo:hopper-1.3.0").entrypoint([])
 .env({"PYTHONPATH":"/workspace","HF_HOME":"/mnt/halo/hf","TMPDIR":"/mnt/halo/tmp",
       "HALO_DATA_ROOT":"/mnt/halo","HALO_IN_CONTAINER":"1"}))
volume = modal.Volume.from_name("halo-runs", create_if_missing=False, version=2)
TRACKS = {  # track -> (base, revision, ckpt_dir, kind, gpu, batch)
 "ft-inkling": ("thinkingmachines/Inkling-2-Mini","fcd43a4241eb71e9f56f5f4d4bb125438cc613d9","/mnt/halo/checkpoints/wave0fix-ft-inkling-lora/checkpoint-62","vlm","H200",4),
 "ft-meta": ("meta-models/Muse-Glimmer-30B","1297fd7dfeac4598948a5d15886968435c81c2b7","/mnt/halo/checkpoints/wave0fix-ft-meta-lora/checkpoint-232","vlm","H200",4),
 "ft-gemma": ("google/gemma-4-26B-A4B-it","4d7ae4984b7db7de8f8457170b3f1a419ee76d52","/mnt/halo/checkpoints/wave0fix-ft-gemma-lora/checkpoint-58","vlm","H100",4),
 "ft-gpt-oss": ("openai/gpt-oss-20b","6cee5e81ee83917806bbde320786a8fb61efebee","/mnt/halo/checkpoints/wave0fix-ft-gptoss-lora/checkpoint-232","causal","H100",8),
 "ft-nemotron": ("nvidia/NVIDIA-Nemotron-3.5-Lightning-30B-A3B-BF16",None,"/mnt/halo/checkpoints/wave0fix-ft-nemotron-lora/checkpoint-42","causal","H200",4),
}
def _eval(track):
    import torch
    base, rev, ckpt, kind, _gpu, B = TRACKS[track]
    assert Path(ckpt).is_dir(), f"ckpt missing {ckpt}: {sorted(os.listdir(Path(ckpt).parent)) if Path(ckpt).parent.exists() else 'no parent'}"
    files = sorted(os.listdir(ckpt)); print("CKPT_LS", files, flush=True)
    hashes = {}
    for name in files:
        p = Path(ckpt)/name
        if p.is_file():  # hash every file incl. all 9 merged shards; index alone does not pin shard bytes
            hashes[name] = {"bytes": p.stat().st_size, "sha256": hashlib.sha256(p.read_bytes()).hexdigest()}
    print("CKPT_HASHES", json.dumps(hashes), flush=True)
    assert hashes.get("model.safetensors.index.json",{}).get("sha256")=="bdfa905db2182475d2e10faa4ef59ddda2fca538e3750570c4c511f035706192", "index pin mismatch"
    assert hashes.get("config.json",{}).get("sha256")=="f350b1d9f7198c04d5203d461f3717177894a62f219e45edf34812bccbd2ef3b", "config pin mismatch"
    _pb=Path("/mnt/halo/wave0fix1955/prompts.jsonl").read_bytes(); assert hashlib.sha256(_pb).hexdigest()=="4193989509490caa328ebe1216a0682253c107dceb773e7902b601625e0b20bd", "prompts pin mismatch"
    prompts = [json.loads(l) for l in _pb.decode().splitlines()]
    assert len(prompts) == 356, len(prompts)
    is_adapter = (Path(ckpt)/"adapter_config.json").exists()
    print(f"track={track} base={base} rev={rev} ckpt={ckpt} adapter={is_adapter}", flush=True)
    if kind == "vlm":
        from transformers import AutoModelForImageTextToText, AutoProcessor
        processor = AutoProcessor.from_pretrained(base, revision=rev)
        tok = getattr(processor, "tokenizer", None) or processor
        apply = lambda msgs: processor.apply_chat_template(msgs, tokenize=False, add_generation_prompt=True)
        load_base = lambda: AutoModelForImageTextToText.from_pretrained(base, revision=rev, torch_dtype=torch.bfloat16, device_map="cuda:0").eval()
        load_ckpt = lambda: AutoModelForImageTextToText.from_pretrained(ckpt, torch_dtype=torch.bfloat16, device_map="cuda:0").eval()
    else:
        from transformers import AutoModelForCausalLM, AutoTokenizer
        tok = AutoTokenizer.from_pretrained(base, revision=rev)
        # FIX2 channel audit: training template generation prompt = empty analysis then final.
        apply = lambda msgs: f"<|start|>user<|message|>{msgs[0]['content']}<|end|><|start|>assistant<|channel|>analysis<|message|><|end|><|start|>assistant<|channel|>final<|message|>"
        load_base = lambda: AutoModelForCausalLM.from_pretrained(base, revision=rev, torch_dtype=torch.bfloat16, device_map="cuda:0").eval()
        load_ckpt = lambda: AutoModelForCausalLM.from_pretrained(ckpt, torch_dtype=torch.bfloat16, device_map="cuda:0").eval()
    tok.padding_side = "left"
    if tok.pad_token is None: tok.pad_token = tok.eos_token
    model = load_base(); model.config.output_router_logits=False
    def generate_all(label, mdl):
        outs = []
        for i in range(0, len(prompts), B):
            batch = prompts[i:i+B]
            texts = [apply([{"role":"user","content":r["prompt"]}]) for r in batch]
            enc = tok(texts, return_tensors="pt", padding=True).to("cuda")
            with torch.no_grad():
                gen = mdl.generate(**enc, max_new_tokens=96, do_sample=False, pad_token_id=tok.pad_token_id)
            for j, r in enumerate(batch):
                new = gen[j][enc["input_ids"].shape[1]:]
                outs.append({**r, "model": label, "output": tok.decode(new, skip_special_tokens=True).strip()})
            print(f"{label} {min(i+B,len(prompts))}/{len(prompts)}", flush=True)
        return outs
    results = generate_all("base", model)
    if is_adapter:
        from peft import PeftModel
        model = PeftModel.from_pretrained(model, ckpt).eval()
    else:
        del model; torch.cuda.empty_cache(); model = load_ckpt(); model.config.output_router_logits=False; print("FIX output_router_logits=False for merged ckpt generate", flush=True)
    results += generate_all("trained", model)
    outdir = Path(f"/mnt/halo/eval/wave0fix-{track}-finalchannel"); outdir.mkdir(parents=True, exist_ok=True)
    with open(outdir/"outputs.jsonl","w") as f:
        for r in results: f.write(json.dumps(r)+"\n")
    meta = {"track":track,"base":base,"revision":rev,"ckpt":ckpt,"adapter":is_adapter,
            "hashes":hashes,"ckpt_files":files,"n_prompts":len(prompts),
            "n_outputs":len(results),"greedy":True,"max_new_tokens":96,"batch":B}
    (outdir/"meta.json").write_text(json.dumps(meta, indent=2))
    volume.commit(); print("META", json.dumps(meta), flush=True)
    return meta

@app.function(image=image, gpu="H200", volumes={"/mnt/halo":volume}, timeout=3600)
def eval_h200(track: str) -> dict: return _eval(track)
@app.function(image=image, gpu="H100", volumes={"/mnt/halo":volume}, timeout=3600)
def eval_h100(track: str) -> dict: return _eval(track)

@app.local_entrypoint()
def main(track: str="ft-inkling"):
    if track not in TRACKS: raise SystemExit(f"unknown {track}")
    fn = eval_h200 if TRACKS[track][4] == "H200" else eval_h100
    print(fn.remote(track))
