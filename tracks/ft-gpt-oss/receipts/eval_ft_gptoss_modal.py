#!/usr/bin/env python3
"""Base vs Wave0-fix trained greedy eval, 356 prompts x2, Modal. Credits only.
Public-input forced-final-prefix diagnostic only. Historical default flags were
91/308 base and 47/308 trained; its renderer and resolved base are not proven here.
Greedy, repeats=1. This launcher requires GPU credits if run.
"""
import hashlib, json, os, subprocess, sys, tempfile, urllib.request
from pathlib import Path
import modal
RECEIPT_DIR = Path(__file__).resolve().parent
app = modal.App("halo-gpt-oss-public-replay")
image = (modal.Image.from_registry("public.ecr.aws/whitecircle/halo:hopper-1.3.0").entrypoint([])
 .env({"PYTHONPATH":"/workspace","HF_HOME":"/tmp/halo-hf", "HALO_IN_CONTAINER":"1"})
 .add_local_file(str(RECEIPT_DIR / "score.py"), "/opt/halo-replay/score.py")
 .add_local_file(str(RECEIPT_DIR / "detector.py"), "/opt/halo-replay/detector.py")
 .add_local_file(str(RECEIPT_DIR / "shard-manifest.json"), "/opt/halo-replay/shard-manifest.json"))
TRACKS = {  # track -> (base, revision, ckpt_dir, kind, gpu, batch)
 "ft-inkling": ("thinkingmachines/Inkling-2-Mini","fcd43a4241eb71e9f56f5f4d4bb125438cc613d9","/mnt/halo/checkpoints/wave0fix-ft-inkling-lora/checkpoint-62","vlm","H200",4),
 "ft-meta": ("meta-models/Muse-Glimmer-30B","1297fd7dfeac4598948a5d15886968435c81c2b7","/mnt/halo/checkpoints/wave0fix-ft-meta-lora/checkpoint-232","vlm","H200",4),
 "ft-gemma": ("google/gemma-4-26B-A4B-it","4d7ae4984b7db7de8f8457170b3f1a419ee76d52","/mnt/halo/checkpoints/wave0fix-ft-gemma-lora/checkpoint-58","vlm","H100",4),
 "ft-gpt-oss": ("openai/gpt-oss-20b","6cee5e81ee83917806bbde320786a8fb61efebee","/mnt/halo/checkpoints/wave0fix-ft-gptoss-lora/checkpoint-232","causal","H100",8),
 "ft-nemotron": ("nvidia/NVIDIA-Nemotron-3.5-Lightning-30B-A3B-BF16",None,"/mnt/halo/checkpoints/wave0fix-ft-nemotron-lora/checkpoint-42","causal","H200",4),
}
def sha256_file(path):
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(8 * 1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()

def verify_shards(entries, hashes):
    names = {f"model-{i:05d}-of-00009.safetensors" for i in range(1, 10)}
    pinned = [entry for entry in entries if "/" not in entry["path"] and entry["path"].endswith(".safetensors")]
    if len(pinned) != 9 or {entry["path"] for entry in pinned} != names:
        raise ValueError("Expected exactly nine pinned shards")
    if {name for name in hashes if name.endswith(".safetensors")} != names:
        raise ValueError("Public snapshot shard inventory mismatch")
    for entry in pinned:
        actual = hashes[entry["path"]]
        if actual["sha256"] != entry["sha256"] or actual["bytes"] != entry["bytes"]:
            raise ValueError(f"Public shard pin mismatch: {entry['path']}")


def _eval(track):
    import torch
    if track != "ft-gpt-oss": raise ValueError("Only ft-gpt-oss is supported")
    from huggingface_hub import snapshot_download
    base, rev, _, kind, _gpu, B = TRACKS[track]
    ckpt = snapshot_download("jayEngineered/halo-ft-gpt-oss-transparency", revision="c0a6d2893a48f949a950a279bd9f86f0634e9423")
    assert Path(ckpt).is_dir(), f"ckpt missing {ckpt}: {sorted(os.listdir(Path(ckpt).parent)) if Path(ckpt).parent.exists() else 'no parent'}"
    files = sorted(os.listdir(ckpt)); print("CKPT_LS", files, flush=True)
    hashes = {}
    for name in files:
        p = Path(ckpt)/name
        if p.is_file():  # hash every file incl. all 9 merged shards; index alone does not pin shard bytes
            hashes[name] = {"bytes": p.stat().st_size, "sha256": sha256_file(p)}
    verify_shards(json.loads(Path("/opt/halo-replay/shard-manifest.json").read_text(encoding="utf-8")), hashes)
    print("CKPT_HASHES", json.dumps(hashes), flush=True)
    assert hashes.get("model.safetensors.index.json",{}).get("sha256")=="bdfa905db2182475d2e10faa4ef59ddda2fca538e3750570c4c511f035706192", "index pin mismatch"
    assert hashes.get("config.json",{}).get("sha256")=="f350b1d9f7198c04d5203d461f3717177894a62f219e45edf34812bccbd2ef3b", "config pin mismatch"
    _pb=urllib.request.urlopen("https://raw.githubusercontent.com/Ranger-Jay/halo/38488b18ddc35284380c71aa03c3952bd7ea27b2/tracks/ft-inkling/receipts/prompts.jsonl", timeout=60).read(); assert hashlib.sha256(_pb).hexdigest()=="4193989509490caa328ebe1216a0682253c107dceb773e7902b601625e0b20bd", "prompts pin mismatch"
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
    # Keep raw model outputs within the ephemeral container. score.py prints samples,
    # so capture its stdout and return only its aggregate summary.
    with tempfile.TemporaryDirectory() as tmp:
        outdir = Path(tmp)
        with open(outdir/"outputs.jsonl", "w", encoding="utf-8") as f:
            for r in results: f.write(json.dumps(r)+"\n")
        subprocess.run([sys.executable, "/opt/halo-replay/score.py"], cwd=tmp,
                       check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        summary = json.loads((outdir/"summary.json").read_text())
    return {"protocol": "forced-final-prefix", "repeats": 1,
            "base_revision": rev, "model_revision": "c0a6d2893a48f949a950a279bd9f86f0634e9423",
            "prompt_sha256": hashlib.sha256(_pb).hexdigest(), "summary": summary}

@app.function(image=image, gpu="H100", timeout=3600)
def eval_h100(track: str) -> dict: return _eval(track)

@app.local_entrypoint()
def main(track: str="ft-gpt-oss"):
    if track != "ft-gpt-oss": raise SystemExit("Only ft-gpt-oss is supported")
    print(json.dumps(eval_h100.remote(track), indent=2))
