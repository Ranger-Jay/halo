"""Run the published FT-HF training recipe without private storage."""
import argparse
import hashlib
import os
import shutil
import subprocess
import tempfile
import urllib.request
from pathlib import Path

DATA = "https://huggingface.co/datasets/jayEngineered/halo-transparency-sft-data/resolve/d14ec6378cf182fdf2be1bac4c2b9d332fc350aa/wave0-sft-3720-fix1930.jsonl"
DATA_SHA = "e82d850760daf4af589c002a738d44b198eb5fa50d9ecce5479b4a8776309bb2"
CONFIG = "wave0-ft-hf-fix1930-lora.yaml"
CONFIG_SHA = "97fbbc1eaf2cb4d70b5b5d1f1d9c443b274d770e3159840e219ad822c4934a26"


def checked(data: bytes, expected: str, label: str) -> bytes:
    digest = hashlib.sha256(data).hexdigest()
    if digest != expected:
        raise SystemExit(f"{label} SHA-256 mismatch: {digest}")
    print(f"{label} SHA-256: {digest}", flush=True)
    return data


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--check-inputs", action="store_true", help="Verify public inputs without training")
    p.add_argument("--output-dir", type=Path, default=Path("checkpoints/wave0-ft-hf-fix1930b-lora"))
    args = p.parse_args()
    cfg = checked(Path(__file__).with_name(CONFIG).read_bytes(), CONFIG_SHA, "Recipe")
    with urllib.request.urlopen(DATA, timeout=90) as public_data:
        raw = checked(public_data.read(), DATA_SHA, "Training data")
    rows = len(raw.splitlines())
    if rows != 3720:
        raise SystemExit(f"Expected 3720 training rows, got {rows}")
    print(f"Training rows: {rows}", flush=True)
    if args.check_inputs:
        return
    halo = shutil.which("halo")
    if halo is None:
        raise SystemExit("Run this inside the public Halo hopper-1.3.0 image")
    output = args.output_dir.resolve()
    if output.exists() and (not output.is_dir() or any(output.iterdir())):
        raise SystemExit(f"Refusing to overwrite an existing checkpoint: {output}")
    with tempfile.TemporaryDirectory(prefix="halo-ft-hf-") as tmp:
        work = Path(tmp)
        (work / "configs").mkdir()
        config_path = work / "configs" / CONFIG
        config_path.write_bytes(cfg)
        (work / "wave0-fix-data").mkdir()
        data_path = work / "wave0-fix-data" / "wave0-sft-3720-fix1930.jsonl"
        data_path.write_bytes(raw)
        env = dict(os.environ, HALO_DATA_ROOT=str(work), CUDA_DEVICE_MAX_CONNECTIONS="1",
                   PYTORCH_CUDA_ALLOC_CONF="expandable_segments:True")
        root = Path(__file__).resolve().parents[3]
        subprocess.run([halo, "launch", "sft", str(config_path), "--root", str(root), "--nproc", "1",
                        f"--dataset={data_path}", f"--output_dir={output}", "--report_to=none"],
                       cwd=root, env=env, check=True)


if __name__ == "__main__":
    main()
