#!/usr/bin/env bash
set -euo pipefail
# Intentionally no launch API call, credentials, status post or artifact upload.
# Use CPU-XL with confirmed eligible credits, no card charge or automatic recharge.
test "${HALO_E_CONFIRM_CREDITS_ONLY:-}" = "1" || { echo 'NO-GO: missing operator verified credits-only gate'; exit 2; }
export E_SHA="dcd39dc94e409a6b077a6309777537d8fb369e5a" C_SHA="9c7a05de67db32c064c668bc950c486777553ff0" OFFICIAL_BASE="85b2d5569cf63d621ebe72243f0675e353854675"
export CUDA_VISIBLE_DEVICES='' HALO_DATASET_NUM_PROC=16
export GIT_TERMINAL_PROMPT=0
work=$(mktemp -d)
cd "$work"
git init -q
git config core.autocrlf false
git remote add origin https://github.com/Ranger-Jay/halo.git
git fetch --no-tags --depth=1 origin "$C_SHA" "$OFFICIAL_BASE"
git checkout --detach -q "$C_SHA"
printf '%s' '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' | base64 -d | gzip -d > "$work/../halo-e.patch-$$"
patch_path="$work/../halo-e.patch-$$"
printf '%s  %s\n' 'a7823bfff2804b5f147fb34df37a62e41ffc2ab29fbba0b85ea63947584c839b' "$patch_path" | sha256sum -c -
git apply --index "$patch_path"
tree=$(git write-tree)
printf '%s' 'dHJlZSBiMWUwYTI3YTBiYmYyODNiODhmOWM0ZTkyZWZiMzg3MGIxZDgyZTk0CnBhcmVudCA5YzdhMDVkZTY3ZGIzMmMwNjRjNjY4YmM5NTBjNDg2Nzc3NTUzZmYwCmF1dGhvciBCdWRkeSBNYWluIDxidWRkeUB1c2Vycy5ub3JlcGx5LmdpdGh1Yi5jb20+IDE3OTcyMDk2NzcgLTA1MDAKY29tbWl0dGVyIEJ1ZGR5IE1haW4gPGJ1ZGR5QHVzZXJzLm5vcmVwbHkuZ2l0aHViLmNvbT4gMTc5NzIwOTY3NyAtMDUwMAoKRnVzZSByYXctdGV4dCByZWplY3Rpb24gaW50byB0aGUgZXhpc3RpbmcgYmF0Y2hlZCBtYXAK' | base64 -d > "$work/../halo-e.commit-$$"
obj_path="$work/../halo-e.commit-$$"
test "$(sed -n '1s/^tree //p' "$obj_path")" = "$tree"
test "$(git hash-object -t commit -w "$obj_path")" = "$E_SHA"
git checkout --detach -q "$E_SHA"
test -z "$(git status --porcelain)"
git diff --quiet "$OFFICIAL_BASE" "$E_SHA" -- scripts/benchmarks/reference || { echo 'NO-GO: kit differs from official base'; exit 3; }
python - <<'PY'
import os
if not set(range(16)) <= os.sched_getaffinity(0):
    raise SystemExit("NO-GO: current provider cpuset cannot pin each of CPUs 0–15 exactly")
PY
mkdir -p "$work/../halo-e-evidence-$$"
evidence="$work/../halo-e-evidence-$$"
export PYTHONPATH="$work${PYTHONPATH:+:$PYTHONPATH}"
export HF_HUB_DISABLE_TELEMETRY=1 PYTHONDONTWRITEBYTECODE=1 HF_HUB_CACHE="$evidence/hub"
taskset -c 0-15 python -c 'import os,pathlib,halo,torch,datasets,transformers; a=sorted(os.sched_getaffinity(0)); print("PREFLIGHT CPUs=",a,"torch=",torch.__version__,"datasets=",datasets.__version__,"transformers=",transformers.__version__); assert a==list(range(16)); assert pathlib.Path(halo.__file__).resolve().is_relative_to(pathlib.Path.cwd())'
# Outside the benchmark clock: pin the fixture tokenizer and fail if any required test skips.
timeout -k 5s 90s python - <<'PYCODE'
from pathlib import Path
from huggingface_hub import snapshot_download
from transformers import AutoTokenizer
repo = "Qwen/Qwen3-0.6B"
sha = "c1899de289a04d12100db370d81485cdf75e47ca"
snap = snapshot_download(repo, revision=sha, allow_patterns=["config.json","tokenizer.json","tokenizer_config.json","vocab.json","merges.txt"], token=False)
assert Path(snap).name == sha
# This cache-only Halo fixture asks for the default revision, so pin its private cache ref.
ref = Path(snap).parents[1] / "refs" / "main"
ref.parent.mkdir(exist_ok=True)
ref.write_text(sha)
assert AutoTokenizer.from_pretrained(repo, local_files_only=True, trust_remote_code=False).is_fast
print("FIXTURE", repo, sha)
PYCODE
t1=test_batched_text_rows_match_the_per_row_map
t2=test_batched_text_fused_rejection_matches_post_filter
HALO_TEST_REQUIRE_HUB_CACHE=1 timeout -k 5s 120s taskset -c 0-15 python -m pytest -q --junitxml "$evidence/preflight.xml" "tests/cpu/data/test_preprocessing.py::$t1" "tests/cpu/data/test_preprocessing.py::$t2"
python - "$evidence/preflight.xml" "$t1" "$t2" <<'PYCODE'
import sys
from collections import Counter
from xml.etree import ElementTree as ET
cases = list(ET.parse(sys.argv[1]).iter("testcase"))
assert Counter(x.get("name") for x in cases)==Counter(sys.argv[2:])
assert all(y.tag not in {"failure", "error", "skipped"} for x in cases for y in x)
print("PREFLIGHT PASS: 2/2 actual tests, zero skips")
PYCODE
# Untimed evidence pass in separate output/cache directories before the official run.
cat > "$evidence/full_mask_check.py" <<'PYCODE'
import json
import os
import sys
from pathlib import Path
from huggingface_hub import snapshot_download
from scripts.benchmarks.reference import preparation as p
from scripts.benchmarks.reference.launching import TOKENIZER_FILES, render_config

root = Path(sys.argv[1])
side = sys.argv[2]
sample = root / "parity-sample.parquet"
meta = p.fetch_sample(sample, rows=100000)
assert meta["file_sha256"] == "6c28be092469c33d983d50786511908b4a77261e8dda3c677e8c2d04f1889bcf", meta
snap = snapshot_download(
    "thinkingmachines/Inkling-2-Small", revision="885d78bfca61a7e9a498e33cfa7ad35850533b8c",
    allow_patterns=TOKENIZER_FILES, token=False,
)
output = root / f"mask-parity-{side}"
output.mkdir(exist_ok=False)
cfg = Path("scripts/benchmarks/reference/configs/preparation-fineweb-edu.yaml")
rendered = output / "preparation.yaml"
rendered.write_text(render_config(cfg.read_text(), {
    "REF_DATA": str(sample), "REF_MODEL_DIR": snap, "REF_OUTPUT_DIR": str(output / "unused"),
    "REF_OUT": str(output / "unused.json"), "REF_ROOT": str(root),
}))
os.environ["HF_DATASETS_CACHE"] = str(output / "cache")
digest_rows = p.digest_rows

def digest_with_masks(dataset, columns):
    return digest_rows(dataset, ("input_ids", "attention_mask"))

# Augment only this validation process. No kit bytes or official timed process are modified.
p.digest_rows = digest_with_masks
d = p.measure("tokenization", str(rendered), [])
keys = ("halo_commit", "content_sha256", "batch_digests", "digest_columns", "total_tokens", "tokenized_rows", "workers", "cpus_pinned")
(output / "proof.json").write_text(json.dumps({k: d[k] for k in keys}, sort_keys=True))
PYCODE
git worktree add --detach --quiet "$evidence/base-tree" "$OFFICIAL_BASE"
(
  cd "$evidence/base-tree"
  PYTHONPATH="$PWD" timeout -k 5s 360s taskset -c 0-15 python "$evidence/full_mask_check.py" "$evidence" base
)
PYTHONPATH="$PWD" timeout -k 5s 360s taskset -c 0-15 python "$evidence/full_mask_check.py" "$evidence" head
python - "$evidence" "$OFFICIAL_BASE" "$E_SHA" <<'PYCODE'
import json
import sys
from pathlib import Path
root = Path(sys.argv[1])
a, b = [json.loads((root / f"mask-parity-{side}" / "proof.json").read_text()) for side in ("base", "head")]
assert a.pop("halo_commit") == sys.argv[2]
assert b.pop("halo_commit") == sys.argv[3]
assert a == b and a["digest_columns"] == ["input_ids", "attention_mask"]
assert a["cpus_pinned"] == list(range(16)) and a["workers"] == 16
assert a["total_tokens"] == 110427680 and a["tokenized_rows"] > 0
print("FULL MASK PARITY PASS", a["content_sha256"], a["tokenized_rows"], a["total_tokens"])
PYCODE
echo "PREREG base=$OFFICIAL_BASE head=$E_SHA parent=$C_SHA repeats=3 row=inkling2-small-tokenization-cpu16"
set +e
timeout -k 15s 2400s taskset -c 0-15 python scripts/benchmarks/reference/compare.py run inkling2-small-tokenization-cpu16 --base "$OFFICIAL_BASE" --repeats 3 --timeout 180 --root "$evidence/cache" --out "$evidence/result" | tee "$evidence/console.log"
rc="${PIPESTATUS[0]}"
set -e
find "$evidence/result" -maxdepth 2 -type f -name '*.json' -print -exec sha256sum '{}' \;
if [ -f "$evidence/result/result.json" ]; then
  echo HALO_RESULT_JSON_BASE64_BEGIN
  base64 -w0 "$evidence/result/result.json"; echo
  echo HALO_RESULT_JSON_BASE64_END
fi
exit "$rc"
