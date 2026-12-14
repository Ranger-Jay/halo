"""Bundled copy (ft-fix2-2102): scrubbed wording only; original sha256 3c35671637b5756319f3073a5b25358b32a30dfcbb58152b741ecc7108ccb63d. Private historical GPU record, not a public replay command."""
#!/usr/bin/env python3
"""Wave0 transparency LoRA SFT on Modal (Halo image, proven route).

Public bases only, Wave0 SFT data only (sha-pinned, verified in-container
before launch; mismatch = abort, no GPU training). No internal-persona data/checkpoint.

Stage first (from this dir):
  modal volume put halo-runs configs /wave0/configs
  modal volume put halo-runs <wave0>/wave0-sft-3000.jsonl /wave0/wave0-data/wave0-sft-3000.jsonl
Launch (smoke first, then full; credits only, billed $0 or stop):
  MODAL_IMAGE_BUILDER_VERSION=2025.06 modal run train_wave0_modal.py --track ft-hf --smoke
  MODAL_IMAGE_BUILDER_VERSION=2025.06 modal run train_wave0_modal.py --track ft-hf
Queue: ft-mistral (1xH100), ft-gpt-oss (H100:8, EP8) — same flags.
"""
import hashlib
import os
import shutil
import subprocess
from pathlib import Path

import modal

APP_NAME = "halo-wave0-ft"
VOLUME_NAME = "halo-runs"
HALO_IMAGE = "public.ecr.aws/whitecircle/halo:hopper-1.3.0"
DATA_SHA256 = "54cdf08d31a95d9e553ff074df87de91b0dd31a85bd4cc23d72402b971a35608"

app = modal.App(APP_NAME)
image = (
    modal.Image.from_registry(HALO_IMAGE)
    .entrypoint([])
    .env({
        "PYTHONPATH": "/workspace",
        "CUDA_DEVICE_MAX_CONNECTIONS": "1",
        "PYTORCH_CUDA_ALLOC_CONF": "expandable_segments:True",
        "HF_HOME": "/mnt/halo/hf",
        "HF_DATASETS_CACHE": "/mnt/halo/hf/datasets",
        "TMPDIR": "/mnt/halo/tmp",
        "HALO_DATA_ROOT": "/mnt/halo",
        "HALO_IN_CONTAINER": "1",
    })
)
volume = modal.Volume.from_name(VOLUME_NAME, create_if_missing=False, version=2)

TRACKS = {  # track -> (config file, nproc, checkpoint dir on volume)
    "ft-hf": ("wave0-ft-hf-qwen3vl8b-lora.yaml", 1,
              "/mnt/halo/checkpoints/wave0-ft-hf-qwen3vl8b-lora"),
    "ft-mistral": ("wave0-ft-mistral-ministral14b-lora.yaml", 1,
                   "/mnt/halo/checkpoints/wave0-ft-mistral-ministral14b-lora"),
    "ft-gpt-oss": ("wave0-ft-gptoss-20b-lora.yaml", 8,
                   "/mnt/halo/checkpoints/wave0-ft-gptoss-20b-lora"),
}


def _stage_and_launch(track: str, smoke: bool) -> int:
    config_file, nproc, ckpt_dir = TRACKS[track]
    data_src = Path("/mnt/halo/wave0/wave0-data/wave0-sft-3000.jsonl")
    digest = hashlib.sha256(data_src.read_bytes()).hexdigest()
    print(f"wave0 data sha256={digest}", flush=True)
    if digest != DATA_SHA256:
        print("ABORT: data sha mismatch, not launching", flush=True)
        return 2
    for subdir in ("hf", "hf/datasets", "tmp", "checkpoints"):
        (Path("/mnt/halo") / subdir).mkdir(parents=True, exist_ok=True)
    workspace = Path("/workspace")
    (workspace / "configs").mkdir(parents=True, exist_ok=True)
    shutil.copy2(Path("/mnt/halo/wave0/configs") / config_file,
                 workspace / "configs" / config_file)
    if (workspace / "wave0-data").exists():
        shutil.rmtree(workspace / "wave0-data")
    shutil.copytree("/mnt/halo/wave0/wave0-data", workspace / "wave0-data")
    os.chdir(workspace)
    cmd = ["halo", "launch", "sft", f"configs/{config_file}",
           "--nproc", str(nproc),
           f"--output_dir={ckpt_dir}", "--report_to=none"]
    if smoke:
        cmd += ["--max_steps=5", "--save_strategy=no"]
    print("launching:", " ".join(cmd), flush=True)
    return subprocess.run(cmd, check=False).returncode


@app.function(image=image, gpu="H100", volumes={"/mnt/halo": volume},
              timeout=2 * 3600)
def train_1gpu(track: str, smoke: bool = False) -> int:
    try:
        return _stage_and_launch(track, smoke)
    finally:
        volume.commit()


@app.function(image=image, gpu="H100:8", volumes={"/mnt/halo": volume},
              timeout=2 * 3600)
def train_8gpu(track: str, smoke: bool = False) -> int:
    try:
        return _stage_and_launch(track, smoke)
    finally:
        volume.commit()


@app.local_entrypoint()
def main(track: str = "ft-hf", smoke: bool = False):
    if track not in TRACKS:
        raise SystemExit(f"unknown track {track}; choose {sorted(TRACKS)}")
    fn = train_8gpu if TRACKS[track][1] == 8 else train_1gpu
    rc = fn.remote(track, smoke)
    print(f"track={track} smoke={smoke} exit_code={rc}")
    if rc != 0:
        raise SystemExit(rc)
