#!/usr/bin/env python3
"""Launch Jay's Halo Mouse training runs on Modal.

Three runs, one per config in configs/:

- distill: teacher distillation, Qwen3-VL-32B teacher teaches the
  Qwen3-VL-4B student. 8x H100.
- smpo: SMPO preference refinement on the joke pairs, from the MERGED
  distill output. 1x H100.
- dpo: DPO on the same pairs, for comparison with SMPO. 1x H100.

The configs and the data live on a Modal Volume ("halo-runs") at
/mnt/halo, uploaded before the first run (see configs/MODAL_RUN.md).
Each function copies them into the Halo checkout layout inside the
container (/workspace/configs/, /workspace/mouse-data/) and runs the
documented `whitehalo launch` command from /workspace, with the
checkpoint output redirected to the Volume so it survives the run.

No secret, token, or API key is in this file. The base model and the
teacher are public on the Hugging Face Hub, so no Hugging Face secret
is attached. Run this from a machine where Modal is installed and
authenticated (`modal setup`); that is Jay's Modal account, workspace
"jayriet123".

Usage:
  modal run train_halo_modal.py --config distill
  modal run train_halo_modal.py --config merge     # fold LoRA into base
  modal run train_halo_modal.py --config smpo
  modal run train_halo_modal.py --config dpo
  modal run train_halo_modal.py --config distill --smoke   # 5-step smoke test
  modal run train_halo_modal.py --config smpo --resume   # resume from the newest checkpoint
  modal run train_halo_modal.py --config dpo --resume    # (Halo refuses a fresh start into a non-empty output_dir)

  # Second student (8B, same narrowed Boons data):
  modal run train_halo_modal.py --config distill-8b-narrow --smoke
  modal run train_halo_modal.py --config distill-8b-narrow
  modal run train_halo_modal.py --config merge-8b-narrow
  modal run train_halo_modal.py --config smpo-8b-narrow   # 2x H100
  modal run train_halo_modal.py --config dpo-8b-narrow    # 2x H100

Do NOT run a real training job from an untested checkout. Run the
smoke test first: it proves the 32B teacher loads, the run takes the
VLM path, and the base64 images decode, before any GPU hours are spent.
"""

import os
import shutil
import subprocess
from pathlib import Path

import modal

APP_NAME = "halo-mouse-ft-meta"
VOLUME_NAME = "halo-runs"
HALO_IMAGE = "public.ecr.aws/whitecircle/halo:hopper-1.3.0"

app = modal.App(APP_NAME)

image = (
    modal.Image.from_registry(HALO_IMAGE)
    .entrypoint([])
    .env(
        {
            "PYTHONPATH": "/workspace",
            "CUDA_DEVICE_MAX_CONNECTIONS": "1",
            "PYTORCH_CUDA_ALLOC_CONF": "expandable_segments:True",
            "HF_HOME": "/mnt/halo/hf",
            "HF_DATASETS_CACHE": "/mnt/halo/hf/datasets",
            "TMPDIR": "/mnt/halo/tmp",
            "HALO_DATA_ROOT": "/mnt/halo",
            # Inside a Modal container there is no Docker daemon to
            # reach; tell whitehalo that up front.
            "HALO_IN_CONTAINER": "1",
        }
    )
)

volume = modal.Volume.from_name(VOLUME_NAME, create_if_missing=True, version=2)

# config name -> (whitehalo method, config file, nproc)
RUNS = {
    "distill": ("teacher-distill", "distill-qwen3vl-4b-from-32b.yaml", 8),
    "smpo": ("smpo", "smpo-qwen3vl-4b.yaml", 1),
    "dpo": ("dpo", "dpo-qwen3vl-4b.yaml", 1),
    "distill-narrow": (
        "teacher-distill",
        "distill-qwen3vl-4b-narrow.yaml",
        8,
    ),
    "smpo-narrow": ("smpo", "smpo-qwen3vl-4b-narrow.yaml", 1),
    "dpo-narrow": ("dpo", "dpo-qwen3vl-4b-narrow.yaml", 1),
    # 8B narrow run (second student): same data, bigger student.
    # SMPO/DPO are full fine-tunes of an 8B model, so they run on 2
    # GPUs: the AdamW state alone (~64 GB) does not fit one 80 GB card.
    "distill-8b-narrow": (
        "teacher-distill",
        "distill-qwen3vl-8b-narrow.yaml",
        8,
    ),
    "smpo-8b-narrow": ("smpo", "smpo-qwen3vl-8b-narrow.yaml", 2),
    "dpo-8b-narrow": ("dpo", "dpo-qwen3vl-8b-narrow.yaml", 2),
}

# Where each run's checkpoint lands on the Volume.
CHECKPOINT_DIRS = {
    "distill": "/mnt/halo/checkpoints/distill-qwen3vl-4b-from-32b",
    "smpo": "/mnt/halo/checkpoints/smpo-qwen3vl-4b",
    "dpo": "/mnt/halo/checkpoints/dpo-qwen3vl-4b",
    "distill-narrow": "/mnt/halo/checkpoints/distill-qwen3vl-4b-narrow",
    "smpo-narrow": "/mnt/halo/checkpoints/smpo-qwen3vl-4b-narrow",
    "dpo-narrow": "/mnt/halo/checkpoints/dpo-qwen3vl-4b-narrow",
    "distill-8b-narrow": "/mnt/halo/checkpoints/distill-qwen3vl-8b-narrow",
    "smpo-8b-narrow": "/mnt/halo/checkpoints/smpo-qwen3vl-8b-narrow",
    "dpo-8b-narrow": "/mnt/halo/checkpoints/dpo-qwen3vl-8b-narrow",
}

# SMPO and DPO start from the merged distill output, not from the
# adapter directory. The merge step must have run before either of
# them launches.
MERGED_DISTILL = "/mnt/halo/checkpoints/distill-qwen3vl-4b-from-32b-merged"
MERGED_DISTILL_NARROW = "/mnt/halo/checkpoints/distill-qwen3vl-4b-narrow-merged"
MERGED_DISTILL_8B_NARROW = "/mnt/halo/checkpoints/distill-qwen3vl-8b-narrow-merged"

# The final distill checkpoint holding the PEFT adapter.
DISTILL_ADAPTER = "/mnt/halo/checkpoints/distill-qwen3vl-4b-from-32b/checkpoint-174"
DISTILL_NARROW_DIR = "/mnt/halo/checkpoints/distill-qwen3vl-4b-narrow"
DISTILL_8B_NARROW_DIR = "/mnt/halo/checkpoints/distill-qwen3vl-8b-narrow"


def _latest_checkpoint(out_dir: str) -> str:
    """Return the highest-numbered checkpoint-* subdir of out_dir."""
    parent = Path(out_dir)
    ckpts = [
        p
        for p in parent.iterdir()
        if p.is_dir() and p.name.startswith("checkpoint-")
    ]
    if not ckpts:
        raise FileNotFoundError(f"no checkpoint-* subdir in {out_dir}")
    latest = max(ckpts, key=lambda p: int(p.name.split("-")[1]))
    return str(latest)


def _merge_adapter(adapter: str | None = None, output: str | None = None) -> int:
    """Fold the distill LoRA adapter into the base model.

    Runs inside the Modal container. Returns the merge script's exit
    code. The merged model lands on the Volume at MERGED_DISTILL (or
    the given output). Defaults merge the original distill run; pass
    adapter=None with output=MERGED_DISTILL_NARROW to merge the narrow
    run's newest checkpoint (auto-detected).
    """
    if adapter is None:
        adapter = DISTILL_ADAPTER
    if output is None:
        output = MERGED_DISTILL
    for subdir in ("hf", "hf/datasets", "tmp", "checkpoints"):
        (Path("/mnt/halo") / subdir).mkdir(parents=True, exist_ok=True)

    os.chdir("/workspace")

    cmd = [
        "python",
        "scripts/after_training/merge_peft_adapters.py",
        f"--adapter_dir={adapter}",
        f"--output_dir={output}",
    ]
    print("merging:", " ".join(cmd), flush=True)
    result = subprocess.run(cmd, check=False)
    return result.returncode


def _stage_and_launch(config_name: str, smoke: bool, resume: bool = False) -> int:
    """Copy configs + data into the checkout layout, then launch.

    Runs inside the Modal container. Returns whitehalo's exit code.
    """
    method, config_file, nproc = RUNS[config_name]

    for subdir in ("hf", "hf/datasets", "tmp", "checkpoints"):
        (Path("/mnt/halo") / subdir).mkdir(parents=True, exist_ok=True)

    # Reproduce the checkout layout the configs assume: launch CWD is
    # the checkout root, configs in configs/, data in mouse-data/.
    workspace = Path("/workspace")
    (workspace / "configs").mkdir(parents=True, exist_ok=True)
    shutil.copy2(
        Path("/mnt/halo/mouse/configs") / config_file,
        workspace / "configs" / config_file,
    )
    if (workspace / "mouse-data").exists():
        shutil.rmtree(workspace / "mouse-data")
    shutil.copytree("/mnt/halo/mouse-data", workspace / "mouse-data")

    os.chdir(workspace)

    cmd = [
        # Inside the official Halo image the CLI is `halo`, not
        # `whitehalo` (the PyPI package name). `whitehalo` is not
        # installed in the image at all.
        "halo",
        "launch",
        method,
        f"configs/{config_file}",
        "--nproc",
        str(nproc),
        f"--output_dir={CHECKPOINT_DIRS[config_name]}",
        "--report_to=none",
    ]
    if config_name in ("smpo", "dpo"):
        cmd.append(f"--model_name_or_path={MERGED_DISTILL}")
    if config_name in ("smpo-narrow", "dpo-narrow"):
        cmd.append(f"--model_name_or_path={MERGED_DISTILL_NARROW}")
    if config_name in ("smpo-8b-narrow", "dpo-8b-narrow"):
        cmd.append(f"--model_name_or_path={MERGED_DISTILL_8B_NARROW}")
    if resume:
        # Resume from the newest checkpoint in the output dir (Halo
        # auto-detects it). Needed when a run was interrupted: Halo
        # refuses to start fresh into a non-empty output_dir.
        cmd.append("--resume_from_checkpoint=true")
    if smoke:
        # 5 steps, no save, no logging. Proves the run loads and takes
        # the right path before any real GPU time is spent.
        cmd += ["--max_steps=5", "--save_strategy=no"]

    print("launching:", " ".join(cmd), flush=True)
    result = subprocess.run(cmd, check=False)
    return result.returncode


FT_META_CONFIG = "mouse-glimmer-30b-lora.yaml"
FT_META_OUT = "/mnt/halo/checkpoints/ft-meta-glimmer-30b"
FT_META_ADAPTER = "/mnt/halo/checkpoints/ft-meta-glimmer-30b/checkpoint-64"
FT_META_MERGED = "/mnt/halo/checkpoints/ft-meta-glimmer-30b-merged"


def _stage_and_launch_ft_meta(smoke: bool) -> int:
    """Stage the Glimmer LoRA config + narrow dataset, then launch SFT.

    Runs inside the Modal container. Returns halo's exit code.
    Config: configs/mouse-glimmer-30b-lora.yaml (ENTRY.md; 64 steps,
    128 rows/step, 1x H200). The jinja template the config names ships
    in the Halo image's checkout at /workspace/jinja-templates/.
    """
    for subdir in ("hf", "hf/datasets", "tmp", "checkpoints"):
        (Path("/mnt/halo") / subdir).mkdir(parents=True, exist_ok=True)

    workspace = Path("/workspace")
    (workspace / "configs").mkdir(parents=True, exist_ok=True)
    shutil.copy2(
        Path("/mnt/halo/mouse/configs") / FT_META_CONFIG,
        workspace / "configs" / FT_META_CONFIG,
    )
    # The Halo image's checkout lacks jinja-templates/muse-glimmer/, so
    # stage the template the config names from the Volume as well.
    jinja_dir = workspace / "jinja-templates" / "muse-glimmer"
    jinja_dir.mkdir(parents=True, exist_ok=True)
    shutil.copy2(
        "/mnt/halo/mouse/jinja-templates/muse-glimmer/muse-glimmer-reasoning-effort.jinja",
        jinja_dir / "muse-glimmer-reasoning-effort.jinja",
    )
    (workspace / "mouse-data").mkdir(parents=True, exist_ok=True)
    shutil.copy2(
        "/mnt/halo/mouse-data/mouse-distill-narrow-glimmer.jsonl",
        workspace / "mouse-data" / "mouse-distill-narrow-glimmer.jsonl",
    )

    os.chdir(workspace)

    cmd = [
        "halo",
        "launch",
        "sft",
        f"configs/{FT_META_CONFIG}",
        "--nproc",
        "1",
        f"--output_dir={FT_META_OUT}",
        "--report_to=none",
    ]
    if smoke:
        # 5 steps, no save. Proves the model loads, the VLM path is
        # taken (text-only rows), and a tool-call row renders, before
        # any real GPU time is spent.
        cmd += ["--max_steps=5", "--save_strategy=no"]

    print("launching:", " ".join(cmd), flush=True)
    result = subprocess.run(cmd, check=False)
    return result.returncode


@app.function(
    image=image,
    # H200 (141 GB) is REQUIRED: the shipped Glimmer LoRA recipe peaks
    # at 89.8 GiB, above an H100's 80 GB.
    gpu="H200",
    volumes={"/mnt/halo": volume},
    timeout=4 * 3600,
)
def train_ft_meta(smoke: bool = False) -> int:
    try:
        return _stage_and_launch_ft_meta(smoke)
    finally:
        # Checkpoints land on the Volume only after a commit.
        volume.commit()


@app.function(
    image=image,
    gpu="H100",
    volumes={"/mnt/halo": volume},
    timeout=2 * 3600,
)
def merge_ft_meta() -> int:
    try:
        return _merge_adapter(adapter=FT_META_ADAPTER, output=FT_META_MERGED)
    finally:
        volume.commit()


@app.function(
    image=image,
    gpu="H100:8",
    volumes={"/mnt/halo": volume},
    timeout=12 * 3600,
)
def train_distill(smoke: bool = False) -> int:
    try:
        return _stage_and_launch("distill", smoke)
    finally:
        # Checkpoints land on the Volume only after a commit.
        volume.commit()


@app.function(
    image=image,
    gpu="H100:8",
    volumes={"/mnt/halo": volume},
    timeout=12 * 3600,
)
def train_distill_narrow(smoke: bool = False) -> int:
    try:
        return _stage_and_launch("distill-narrow", smoke)
    finally:
        volume.commit()


@app.function(
    image=image,
    gpu="H100",
    volumes={"/mnt/halo": volume},
    timeout=4 * 3600,
)
def train_smpo(smoke: bool = False, resume: bool = False) -> int:
    try:
        return _stage_and_launch("smpo", smoke, resume)
    finally:
        volume.commit()


@app.function(
    image=image,
    gpu="H100",
    volumes={"/mnt/halo": volume},
    timeout=4 * 3600,
)
def train_smpo_narrow(smoke: bool = False, resume: bool = False) -> int:
    try:
        return _stage_and_launch("smpo-narrow", smoke, resume)
    finally:
        volume.commit()


@app.function(
    image=image,
    gpu="H100",
    volumes={"/mnt/halo": volume},
    timeout=2 * 3600,
)
def merge_adapter() -> int:
    try:
        return _merge_adapter()
    finally:
        volume.commit()


@app.function(
    image=image,
    gpu="H100",
    volumes={"/mnt/halo": volume},
    timeout=2 * 3600,
)
def merge_adapter_narrow() -> int:
    try:
        adapter = _latest_checkpoint(DISTILL_NARROW_DIR)
        print(f"narrow merge: newest distill checkpoint is {adapter}", flush=True)
        return _merge_adapter(adapter=adapter, output=MERGED_DISTILL_NARROW)
    finally:
        volume.commit()


@app.function(
    image=image,
    gpu="H100",
    volumes={"/mnt/halo": volume},
    timeout=4 * 3600,
)
def train_dpo(smoke: bool = False, resume: bool = False) -> int:
    try:
        return _stage_and_launch("dpo", smoke, resume)
    finally:
        volume.commit()


@app.function(
    image=image,
    # H200 (141 GB) is REQUIRED for the 8B distill: the 32B teacher
    # (~62 GiB) plus the 8B student (~16 GiB) OOM on H100 at teacher
    # load (18.08 in use + 62.12 warmup = 80.2 > 79.19 GiB).
    # Confirmed systematic: two full H100 runs OOM'd identically.
    # The H100 smoke test passed once (razor-thin margin), but the
    # full run OOMs deterministically. H200 has ample headroom.
    gpu="H200:8",
    volumes={"/mnt/halo": volume},
    timeout=12 * 3600,
)
def train_distill_8b_narrow(smoke: bool = False) -> int:
    try:
        return _stage_and_launch("distill-8b-narrow", smoke)
    finally:
        volume.commit()


@app.function(
    image=image,
    gpu="H100:2",
    volumes={"/mnt/halo": volume},
    timeout=4 * 3600,
)
def train_smpo_8b_narrow(smoke: bool = False, resume: bool = False) -> int:
    try:
        return _stage_and_launch("smpo-8b-narrow", smoke, resume)
    finally:
        volume.commit()


@app.function(
    image=image,
    gpu="H100",
    volumes={"/mnt/halo": volume},
    timeout=2 * 3600,
)
def merge_adapter_8b_narrow() -> int:
    try:
        adapter = _latest_checkpoint(DISTILL_8B_NARROW_DIR)
        print(f"8b narrow merge: newest distill checkpoint is {adapter}", flush=True)
        return _merge_adapter(adapter=adapter, output=MERGED_DISTILL_8B_NARROW)
    finally:
        volume.commit()


@app.function(
    image=image,
    gpu="H100:2",
    volumes={"/mnt/halo": volume},
    timeout=4 * 3600,
)
def train_dpo_8b_narrow(smoke: bool = False, resume: bool = False) -> int:
    try:
        return _stage_and_launch("dpo-8b-narrow", smoke, resume)
    finally:
        volume.commit()


@app.function(
    image=image,
    gpu="H100",
    volumes={"/mnt/halo": volume},
    timeout=4 * 3600,
)
def train_dpo_narrow(smoke: bool = False, resume: bool = False) -> int:
    try:
        return _stage_and_launch("dpo-narrow", smoke, resume)
    finally:
        volume.commit()


_FUNCTIONS = {
    "ft-meta": train_ft_meta,
    "merge-ft-meta": merge_ft_meta,
    "distill": train_distill,
    "merge": merge_adapter,
    "smpo": train_smpo,
    "dpo": train_dpo,
    "distill-narrow": train_distill_narrow,
    "merge-narrow": merge_adapter_narrow,
    "smpo-narrow": train_smpo_narrow,
    "dpo-narrow": train_dpo_narrow,
    "distill-8b-narrow": train_distill_8b_narrow,
    "merge-8b-narrow": merge_adapter_8b_narrow,
    "smpo-8b-narrow": train_smpo_8b_narrow,
    "dpo-8b-narrow": train_dpo_8b_narrow,
}


@app.local_entrypoint()
def main(config: str, smoke: bool = False, resume: bool = False) -> None:
    if config not in _FUNCTIONS:
        print(
            f"unknown config: {config!r}; choose one of: "
            "ft-meta, distill, merge, smpo, dpo, distill-narrow, merge-narrow, "
            "smpo-narrow, dpo-narrow, distill-8b-narrow, merge-8b-narrow, "
            "smpo-8b-narrow, dpo-8b-narrow"
        )
        raise SystemExit(2)
    if config in ("merge", "merge-narrow", "merge-8b-narrow", "merge-ft-meta"):
        rc = _FUNCTIONS[config].remote()
        if rc != 0:
            raise SystemExit(rc)
        print(f"{config} finished with exit code 0")
        return
    if config in ("smpo", "dpo"):
        print(
            "NOTE: smpo/dpo start from the MERGED distill output at "
            f"{MERGED_DISTILL}. Run the merge step first "
            "(see configs/MODAL_RUN.md) or the launch will fail."
        )
    if config in ("smpo-narrow", "dpo-narrow"):
        print(
            "NOTE: smpo-narrow/dpo-narrow start from the MERGED narrow "
            f"distill output at {MERGED_DISTILL_NARROW}. Run the "
            "merge-narrow step first or the launch will fail."
        )
    if config in ("smpo-8b-narrow", "dpo-8b-narrow"):
        print(
            "NOTE: smpo-8b-narrow/dpo-8b-narrow start from the MERGED 8B "
            f"narrow distill output at {MERGED_DISTILL_8B_NARROW}. Run "
            "the merge-8b-narrow step first or the launch will fail."
        )
    if config in ("smpo", "dpo", "smpo-narrow", "dpo-narrow", "smpo-8b-narrow", "dpo-8b-narrow"):
        rc = _FUNCTIONS[config].remote(smoke=smoke, resume=resume)
    else:
        rc = _FUNCTIONS[config].remote(smoke=smoke)
    if rc != 0:
        raise SystemExit(rc)
    print(f"{config} finished with exit code 0")
