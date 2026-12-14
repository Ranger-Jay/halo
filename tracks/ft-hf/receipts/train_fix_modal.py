#!/usr/bin/env python3
"""ft-hf FIX1930 LoRA retrain on Modal. Credits only, billed $0 or stop.
Stage first:
  modal volume put -f halo-runs configs /wave0-fix/configs
  modal volume put -f halo-runs wave0-sft-3720-fix1930.jsonl /wave0-fix/wave0-fix-data/wave0-sft-3720-fix1930.jsonl
Launch smoke, then full."""
import hashlib, os, shutil, subprocess
from pathlib import Path
import modal

DATA_SHA256 = "e82d850760daf4af589c002a738d44b198eb5fa50d9ecce5479b4a8776309bb2"
CONFIG = "wave0-ft-hf-fix1930-lora.yaml"
CKPT_DIR = "/mnt/halo/checkpoints/wave0-ft-hf-fix1930b-lora"

app = modal.App("halo-ft-hf-fix1930")
image = (modal.Image.from_registry("public.ecr.aws/whitecircle/halo:hopper-1.3.0")
    .entrypoint([])
    .env({"PYTHONPATH": "/workspace", "CUDA_DEVICE_MAX_CONNECTIONS": "1",
          "PYTORCH_CUDA_ALLOC_CONF": "expandable_segments:True",
          "HF_HOME": "/mnt/halo/hf", "HF_DATASETS_CACHE": "/mnt/halo/hf/datasets",
          "TMPDIR": "/mnt/halo/tmp", "HALO_DATA_ROOT": "/mnt/halo",
          "HALO_IN_CONTAINER": "1"}))
volume = modal.Volume.from_name("halo-runs", create_if_missing=False, version=2)

@app.function(image=image, gpu="H100", volumes={"/mnt/halo": volume}, timeout=2*3600)
def train(smoke: bool = False) -> int:
    try:
        data_src = Path("/mnt/halo/wave0-fix/wave0-fix-data/wave0-sft-3720-fix1930.jsonl")
        digest = hashlib.sha256(data_src.read_bytes()).hexdigest()
        print(f"fix data sha256={digest}", flush=True)
        if digest != DATA_SHA256:
            print("ABORT: data sha mismatch", flush=True); return 2
        for sub in ("hf", "hf/datasets", "tmp", "checkpoints"):
            (Path("/mnt/halo")/sub).mkdir(parents=True, exist_ok=True)
        ws = Path("/workspace"); (ws/"configs").mkdir(parents=True, exist_ok=True)
        shutil.copy2(Path("/mnt/halo/wave0-fix/configs")/CONFIG, ws/"configs"/CONFIG)
        if (ws/"wave0-fix-data").exists(): shutil.rmtree(ws/"wave0-fix-data")
        shutil.copytree("/mnt/halo/wave0-fix/wave0-fix-data", ws/"wave0-fix-data")
        os.chdir(ws)
        cmd = ["halo", "launch", "sft", f"configs/{CONFIG}", "--nproc", "1",
               f"--output_dir={CKPT_DIR}", "--report_to=none"]
        if smoke: cmd += ["--max_steps=5", "--save_strategy=no"]
        print("launching:", " ".join(cmd), flush=True)
        return subprocess.run(cmd, check=False).returncode
    finally:
        volume.commit()

@app.local_entrypoint()
def main(smoke: bool = False):
    rc = train.remote(smoke)
    print(f"smoke={smoke} exit_code={rc}")
    if rc != 0: raise SystemExit(rc)
