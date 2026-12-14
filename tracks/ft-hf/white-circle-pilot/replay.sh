#!/usr/bin/env bash
set -euo pipefail
pilot="$(cd "$(dirname "$0")" && pwd)"
work="$(mktemp -d)"
echo "Replay workspace: $work"
cd "$work"
git init -q halo
cd halo
pin=b9da225f323f6deb8153d9db6b7fc401abca8b73
git fetch -q --depth=1 https://github.com/whitecircle/halo.git "$pin"
git checkout -q --detach FETCH_HEAD
test "$(git rev-parse HEAD)" = "$pin"
mkdir pilot-output
cp "$pilot/correctness-evidence/training.jsonl" pilot-output/
printf '%s  %s\n' 89ea7f9ed846853fcf82586dc176bd4398900f78142d9747dae2558da3be02d1 pilot-output/training.jsonl | sha256sum -c -
cp "$pilot/training-template.yaml" training.yaml
python - <<'PY'
from huggingface_hub import snapshot_download
from pathlib import Path
p=Path("training.yaml")
m=snapshot_download(repo_id="Qwen/Qwen3-0.6B",revision="c1899de289a04d12100db370d81485cdf75e47ca")
p.write_text(p.read_text(encoding="utf-8-sig").replace("PILOT_PINNED_LOCAL_MODEL",m),encoding="utf-8")
PY
PYTHONPATH="$PWD" torchrun --nproc_per_node=1 scripts/training/grpo/offline.py training.yaml
ckpt="$(find pilot-output/checkpoints -mindepth 1 -maxdepth 1 -type d -name 'checkpoint-*' | sort -V | tail -1)"
test -n "$ckpt"
python "$pilot/rollout_v2.py" evaluate --model Qwen/Qwen3-0.6B --revision c1899de289a04d12100db370d81485cdf75e47ca --adapter "$ckpt" --holdout "$pilot/holdout.jsonl" --output pilot-output/post-replay.jsonl
sha256sum "$ckpt/adapter_model.safetensors" pilot-output/post-replay.jsonl
