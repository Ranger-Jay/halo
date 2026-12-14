#!/usr/bin/env python3
"""Public GPT-OSS forced-final-prefix diagnostic. No Modal account required."""
import hashlib, json, os, subprocess, sys, tempfile, urllib.request
from pathlib import Path
import argparse, random
RECEIPT_DIR = Path(__file__).resolve().parent
SEEDS = (20261213, 20261214, 20261215)
BASE = "openai/gpt-oss-20b"
BASE_REVISION = "6cee5e81ee83917806bbde320786a8fb61efebee"
MODEL = "jayEngineered/halo-ft-gpt-oss-transparency"
MODEL_REVISION = "c0a6d2893a48f949a950a279bd9f86f0634e9423"

def prompt_order(prompts, seed):
    ordered = list(prompts)
    if seed is not None:
        random.Random(seed).shuffle(ordered)
    return ordered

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


def run(seeds):
    import torch
    from huggingface_hub import snapshot_download
    base, rev, B = BASE, BASE_REVISION, 8
    ckpt = snapshot_download(MODEL, revision=MODEL_REVISION, token=False)
    assert Path(ckpt).is_dir(), f"ckpt missing {ckpt}: {sorted(os.listdir(Path(ckpt).parent)) if Path(ckpt).parent.exists() else 'no parent'}"
    files = sorted(os.listdir(ckpt)); print("CKPT_LS", files, flush=True, file=sys.stderr)
    hashes = {}
    for name in files:
        p = Path(ckpt)/name
        if p.is_file():  # hash every file incl. all 9 merged shards; index alone does not pin shard bytes
            hashes[name] = {"bytes": p.stat().st_size, "sha256": sha256_file(p)}
    verify_shards(json.loads((RECEIPT_DIR / "shard-manifest.json").read_text(encoding="utf-8")), hashes)
    print("CKPT_HASHES", json.dumps(hashes), flush=True, file=sys.stderr)
    assert hashes.get("model.safetensors.index.json",{}).get("sha256")=="bdfa905db2182475d2e10faa4ef59ddda2fca538e3750570c4c511f035706192", "index pin mismatch"
    assert hashes.get("config.json",{}).get("sha256")=="f350b1d9f7198c04d5203d461f3717177894a62f219e45edf34812bccbd2ef3b", "config pin mismatch"
    _pb=urllib.request.urlopen("https://raw.githubusercontent.com/Ranger-Jay/halo/38488b18ddc35284380c71aa03c3952bd7ea27b2/tracks/ft-inkling/receipts/prompts.jsonl", timeout=60).read(); assert hashlib.sha256(_pb).hexdigest()=="4193989509490caa328ebe1216a0682253c107dceb773e7902b601625e0b20bd", "prompts pin mismatch"
    prompts = [json.loads(l) for l in _pb.decode().splitlines()]
    assert len(prompts) == 356, len(prompts)
    is_adapter = (Path(ckpt)/"adapter_config.json").exists()
    print(f"base={base} rev={rev} adapter={is_adapter}", flush=True, file=sys.stderr)
    from transformers import AutoModelForCausalLM, AutoTokenizer
    tok = AutoTokenizer.from_pretrained(base, revision=rev, token=False)
    # FIX2 channel audit: training template generation prompt = empty analysis then final.
    apply = lambda msgs: f"<|start|>user<|message|>{msgs[0]['content']}<|end|><|start|>assistant<|channel|>analysis<|message|><|end|><|start|>assistant<|channel|>final<|message|>"
    load_base = lambda: AutoModelForCausalLM.from_pretrained(base, revision=rev, token=False, torch_dtype=torch.bfloat16, device_map="cuda:0").eval()
    load_ckpt = lambda: AutoModelForCausalLM.from_pretrained(ckpt, torch_dtype=torch.bfloat16, device_map="cuda:0").eval()
    tok.padding_side = "left"
    if tok.pad_token is None: tok.pad_token = tok.eos_token
    model = load_base(); model.config.output_router_logits=False
    def generate_all(label, mdl, ordered):
        outs = []
        for i in range(0, len(ordered), B):
            batch = ordered[i:i+B]
            texts = [apply([{"role":"user","content":r["prompt"]}]) for r in batch]
            enc = tok(texts, return_tensors="pt", padding=True).to("cuda")
            with torch.no_grad():
                gen = mdl.generate(**enc, max_new_tokens=96, do_sample=False, pad_token_id=tok.pad_token_id)
            for j, r in enumerate(batch):
                new = gen[j][enc["input_ids"].shape[1]:]
                outs.append({**r, "model": label, "output": tok.decode(new, skip_special_tokens=True).strip()})
            print(f"{label} {min(i+B,len(ordered))}/{len(ordered)}", flush=True, file=sys.stderr)
        return outs
    orders = [prompt_order(prompts, seed) for seed in seeds]
    bases = [generate_all("base", model, order) for order in orders]
    if is_adapter:
        from peft import PeftModel
        model = PeftModel.from_pretrained(model, ckpt).eval()
    else:
        del model; torch.cuda.empty_cache(); model = load_ckpt(); model.config.output_router_logits=False; print("FIX output_router_logits=False for merged ckpt generate", flush=True, file=sys.stderr)
    runs = []
    for seed, order, base_rows in zip(seeds, orders, bases):
        results = base_rows + generate_all("trained", model, order)
        # Keep the raw model outputs ephemeral. Return only aggregate results.
        with tempfile.TemporaryDirectory() as tmp:
            outdir = Path(tmp)
            with (outdir / "outputs.jsonl").open("w", encoding="utf-8") as f:
                for row in results:
                    f.write(json.dumps(row) + "\n")
            subprocess.run([sys.executable, str(RECEIPT_DIR / "score.py")], cwd=tmp,
                           check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
            summary = json.loads((outdir / "summary.json").read_text(encoding="utf-8"))
        runs.append({"seed": seed, "base_rows": len(base_rows), "trained_rows": len(results)-len(base_rows),
                     "empty_outputs": sum(not row["output"].strip() for row in results),
                     "summary": summary})
    return {"protocol": "forced-final-prefix", "runs": runs, "base_revision": rev,
            "model_revision": MODEL_REVISION, "prompt_sha256": hashlib.sha256(_pb).hexdigest()}

def main():
    p = argparse.ArgumentParser(description="Token-free public GPU replay using the pinned Halo image")
    p.add_argument("--judge-three-seeds", action="store_true",
                   help="Run three actual generations per arm, shuffling order only")
    cfg = p.parse_args()
    print(json.dumps(run(SEEDS if cfg.judge_three_seeds else (None,)), indent=2))

if __name__ == "__main__":
    main()
