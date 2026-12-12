#!/usr/bin/env python3
"""One judge command for the ft-mistral track (Ministral-3-14B LoRA, v2).

Scores EITHER model — the public base model by Hugging Face Hub ID, or
v2 by checkpoint path / Hub ID once published — across all three seeds
on BOTH eval sets (fresh 12 programmatic + held-out 9 programmatic),
using the FROZEN scorers already in this directory. No new scoring
logic lives here: the live path shells out to the committed scorer
entry points (fresh-eval-scorer.py, scorer v3; eval_mouse_mistral.py),
and the replay path re-scores the committed eval JSONs with those same
scoring functions. The only rule applied here is the deterministic
strict-Bed variant (fresh_mission_01 counts 0 for BOTH arms pending
blind confirmation); it is arithmetic on the scored totals, not
scoring logic.

Usage — live (needs a CUDA GPU, ~28 GB for the 14B bf16 weights,
torch + transformers + Pillow; run from tracks/ft-mistral/):

    python3 judge_mistral.py --model mistralai/Ministral-3-14B-Instruct-2512-BF16 --seeds 0 1 2
    python3 judge_mistral.py --model jayEngineered/mouse-ministral3-14b-boons-v2@28835991fbf7b61815349d4eae9d097af7aaa2e1 --seeds 0 1 2

Usage — replay of the recorded turns (no model, no GPU, no Modal;
needs python3 + numpy only):

    python3 judge_mistral.py --replay base
    python3 judge_mistral.py --replay v2

The replay asserts the recorded scores reproduce exactly (score and
detail, every case, every seed) and that the totals match the verified
record below; it exits non-zero on any mismatch. The live path prints
the same per-case/per-seed table but asserts no totals (a new model run
is the measurement, not a reproduction).

Verified record (recomputed from the committed files, Dec 9, 2026):

    arm   fresh script rule   fresh strict-Bed rule   held-out
    base  7/12 every seed     seed 0: 7/12, seeds 1-2: 6/12   6/9 every seed
    v2    10/12 every seed    9/12 every seed                7/9 every seed

Jokes (5 fresh + 4 held-out) are unscored programmatically in every
run; they need blind human scoring per
fresh-eval/blind-human-scoring-protocol.md. Greedy decoding is the
default (temperature 0.0); seeds are repeat checks of the same prompts,
not independent examples. Frozen clock: Friday, December 4, 2026,
2:00 PM Eastern (America/New_York).

What runs where, honestly:
  - Replay: works from any clean checkout of Ranger-Jay/halo-private,
    branch work. This is the smoke-tested path (see REPRODUCE.md).
  - Live, base model: works today; the base model is public on the Hub.
  - Live, v2: published Dec 11, 2026 as
    jayEngineered/mouse-ministral3-14b-boons-v2@28835991fbf7b61815349d4eae9d097af7aaa2e1.
    The judge splits '<repo>@<revision>' and passes --revision to both
    scorers (wiring added Dec 11, mirroring ft-gemma; scoring logic
    unchanged). The whole 'repo@revision' string is never handed to a
    loader.
"""
import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
FRESH_CASES = os.path.join(ROOT, "fresh-eval", "fresh-eval-cases.jsonl")
HELD_CASES = os.path.join(ROOT, "data", "eval_mouse_jobs_narrow.jsonl")
FRESH_SCORER = os.path.join(HERE, "fresh-eval-scorer.py")
HELD_SCORER = os.path.join(HERE, "eval_mouse_mistral.py")
PARSER = os.path.join(HERE, "eval_mouse_mistral.py")

# Verified totals (recomputed from the committed eval JSONs with the
# frozen scorers, Dec 9, 2026; see RESULTS.md FOLLOW-UP / FOLLOW-UP 2).
# The replay path asserts these exactly. Do not edit without re-running
# the rescore and updating RESULTS.md in the same commit.
EXPECTED = {
    "base": {
        "fresh": {0: 7, 1: 7, 2: 7},
        "fresh_strict": {0: 7, 1: 6, 2: 6},
        "held": {0: 6, 1: 6, 2: 6},
    },
    "v2": {
        "fresh": {0: 10, 1: 10, 2: 10},
        "fresh_strict": {0: 9, 1: 9, 2: 9},
        "held": {0: 7, 1: 7, 2: 7},
    },
}
BED_CASE = "fresh_mission_01"
FRESH_PROGRAMMATIC = 12
HELD_PROGRAMMATIC = 9


def sha256(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def load_jsonl(path):
    with open(path) as f:
        return [json.loads(line) for line in f if line.strip()]


def load_eval_files():
    """Parse both eval sets before any model is touched. Returns
    (fresh_cases, held_cases) keyed by id. Aborts if either file is
    missing or the item counts are not the recorded ones."""
    for path, want, name in ((FRESH_CASES, 17, "fresh"),
                             (HELD_CASES, 13, "held-out")):
        if not os.path.exists(path):
            print(f"ABORT: {name} eval file not found: {path}")
            print("Run from a checkout of Ranger-Jay/halo-private, "
                  "branch work (repo root must hold fresh-eval/ and data/).")
            sys.exit(1)
    fresh = {c["id"]: c for c in load_jsonl(FRESH_CASES)}
    held = {c["id"]: c for c in load_jsonl(HELD_CASES)}
    if len(fresh) != 17 or len(held) != 13:
        print(f"ABORT: eval counts changed: fresh {len(fresh)} (want 17), "
              f"held-out {len(held)} (want 13)")
        sys.exit(1)
    print(f"fresh cases: {FRESH_CASES}")
    print(f"  SHA-256 {sha256(FRESH_CASES)} (17 cases, 12 programmatic)")
    print(f"held-out cases: {HELD_CASES}")
    print(f"  SHA-256 {sha256(HELD_CASES)} (13 cases, 9 programmatic)")
    return fresh, held


def strict_bed(per_case):
    """Strict-Bed variant: fresh_mission_01 counts 0 for both arms
    pending blind confirmation. Returns the adjusted total."""
    return sum(0 if cid == BED_CASE else s for cid, s in per_case.items())


def print_report(arm, fresh_by_seed, held_by_seed):
    """Print the per-case/per-seed table and the summary. fresh_by_seed
    / held_by_seed map seed -> {case_id: score} (programmatic only)."""
    print()
    for seed in sorted(fresh_by_seed):
        per = fresh_by_seed[seed]
        script = sum(per.values())
        strict = strict_bed(per)
        detail = " ".join(f"{c.replace('fresh_', '')}={s}"
                          for c, s in per.items())
        print(f"{arm} fresh seed{seed}: script {script}/{FRESH_PROGRAMMATIC} "
              f"strict-Bed {strict}/{FRESH_PROGRAMMATIC} | {detail}")
    print()
    for seed in sorted(held_by_seed):
        per = held_by_seed[seed]
        tot = sum(per.values())
        detail = " ".join(f"{c.replace('eval_', '')}={s}"
                          for c, s in per.items())
        print(f"{arm} heldout seed{seed}: {tot}/{HELD_PROGRAMMATIC} "
              f"(same under both rules) | {detail}")
    print()
    print("SUMMARY (programmatic only; jokes unscored in every run)")
    for seed in sorted(fresh_by_seed):
        f, s = sum(fresh_by_seed[seed].values()), strict_bed(fresh_by_seed[seed])
        h = sum(held_by_seed[seed].values())
        print(f"  seed {seed}: fresh script {f}/{FRESH_PROGRAMMATIC}, "
              f"strict-Bed {s}/{FRESH_PROGRAMMATIC}, "
              f"held-out {h}/{HELD_PROGRAMMATIC}")


# --- replay path: re-score the committed eval JSONs -------------------

def _load_scoring_functions():
    """Load the frozen scoring functions (fresh-eval-scorer.py scorer v3
    + eval_mouse_mistral.py parser) with their torch/transformers
    imports stripped, exactly as rescore_ft_mistral_v2.py does. No
    scoring logic is reimplemented here."""
    import numpy  # noqa: F401  (the scorer imports numpy at module level)

    def load_stripped(path, drop_after=None):
        src = open(path).read()
        if drop_after:
            src = src.split(drop_after)[0]
        src = re.sub(r"^import torch.*$", "", src, flags=re.M)
        src = re.sub(r"^from PIL import.*$", "", src, flags=re.M)
        src = re.sub(r"^from transformers import.*$", "", src, flags=re.M)
        return src

    eval_mouse_ns = {}
    exec(compile(load_stripped(PARSER, drop_after="def main():"),
                 "eval_mouse_mistral.py", "exec"), eval_mouse_ns)
    sys.modules["eval_mouse"] = type(sys)("eval_mouse")
    for _k in ("TOOLS", "extract_tool_calls", "args_match", "norm_arg",
               "norm_time"):
        setattr(sys.modules["eval_mouse"], _k, eval_mouse_ns[_k])

    scorer_ns = {}
    exec(compile(load_stripped(FRESH_SCORER, drop_after="def main():"),
                 "fresh-eval-scorer.py", "exec"), scorer_ns)
    return scorer_ns["score_item"], scorer_ns["call_matches"], \
        eval_mouse_ns["score_tool_item"]


def _fed_after_turn(it, turns, call_matches):
    mocks = it.get("mock_results", [])
    fed = []
    for _resp, calls in turns:
        fed.append(any(call_matches(c, mk["call"])
                       for c in calls for mk in mocks))
    return fed


def run_replay(arm, seeds, fresh_cases, held_cases):
    score_item, call_matches, score_tool_item = _load_scoring_functions()
    print(f"scorer SHA-256: {sha256(FRESH_SCORER)}")
    print(f"parser SHA-256: {sha256(PARSER)}")
    print(f"mode: replay (arm={arm}); no model, no GPU, no Modal")
    fresh_by_seed, held_by_seed = {}, {}
    prefix = "base-mistral" if arm == "base" else "ft-mistral-v2"
    mismatches = 0
    for seed in seeds:
        fresh_by_seed[seed] = {}
        with open(os.path.join(HERE, f"eval-jsons-{arm}",
                               f"{prefix}_fresh_seed{seed}.json")) as f:
            d = json.load(f)
        for r in d["results"]:
            if r["category"] == "jokes":
                continue
            it = fresh_cases[r["id"]]
            turns = [(t["response"], t["calls"]) for t in r["turns"]]
            out = score_item(it, turns, _fed_after_turn(it, turns, call_matches),
                             "replay", seed)
            if out["score"] != r["score"] or out["detail"] != r["detail"]:
                print(f"MISMATCH {arm} fresh seed{seed} {r['id']}: recorded "
                      f"{r['score']} {r['detail']!r} vs recomputed "
                      f"{out['score']} {out['detail']!r}")
                mismatches += 1
            fresh_by_seed[seed][r["id"]] = out["score"]
        if f"{sum(fresh_by_seed[seed].values())}/{FRESH_PROGRAMMATIC}" != \
                d["summary"]["programmatic_total"]:
            print(f"MISMATCH {arm} fresh seed{seed}: summary total drift")
            mismatches += 1
    for seed in seeds:
        held_by_seed[seed] = {}
        with open(os.path.join(HERE, f"eval-jsons-{arm}",
                               f"{prefix}_seed{seed}.json")) as f:
            d = json.load(f)
        for r in d["results"]:
            if r["category"] == "jokes":
                continue
            score, detail = score_tool_item(held_cases[r["id"]],
                                            r["response"],
                                            r["tool_calls_parsed"])
            if score != r["score"] or detail != r["detail"]:
                print(f"MISMATCH {arm} held-out seed{seed} {r['id']}: "
                      f"recorded {r['score']} {r['detail']!r} vs recomputed "
                      f"{score} {detail!r}")
                mismatches += 1
            held_by_seed[seed][r["id"]] = score
        if f"{sum(held_by_seed[seed].values())}/{HELD_PROGRAMMATIC}" != \
                d["summary"]["programmatic_total"]:
            print(f"MISMATCH {arm} held-out seed{seed}: summary total drift")
            mismatches += 1
    print_report(arm, fresh_by_seed, held_by_seed)
    # Assert the totals match the verified record, not just the JSONs.
    for seed in seeds:
        got_f = sum(fresh_by_seed[seed].values())
        got_s = strict_bed(fresh_by_seed[seed])
        got_h = sum(held_by_seed[seed].values())
        exp = EXPECTED[arm]
        if (got_f != exp["fresh"][seed] or got_s != exp["fresh_strict"][seed]
                or got_h != exp["held"][seed]):
            print(f"MISMATCH {arm} seed{seed}: totals fresh {got_f}/12 "
                  f"strict-Bed {got_s}/12 held-out {got_h}/9 vs verified "
                  f"record fresh {exp['fresh'][seed]}/12 strict-Bed "
                  f"{exp['fresh_strict'][seed]}/12 held-out "
                  f"{exp['held'][seed]}/9")
            mismatches += 1
    if mismatches:
        print(f"REPLAY FAILED: {mismatches} mismatch(es).")
        return 1
    print("REPLAY VERIFIED: recorded scores reproduced exactly "
          "(0 mismatches); totals match the verified record.")
    return 0


# --- live path: run the committed scorer entry points -----------------

def preflight():
    """Check the live path can run at all, before any model is loaded.
    Returns True if torch + transformers + Pillow import and a CUDA GPU
    is visible; prints a plain failure and returns False otherwise."""
    code = (
        "import torch, transformers, PIL\n"
        "assert torch.cuda.is_available(), 'no CUDA GPU visible'\n"
        "print('torch', torch.__version__, '| transformers',\n"
        "      transformers.__version__, '| cuda', torch.cuda.get_device_name(0))\n"
    )
    r = subprocess.run([sys.executable, "-c", code],
                       capture_output=True, text=True)
    if r.returncode != 0:
        print("ABORT: live scoring needs torch + transformers + Pillow "
              "and a CUDA GPU (~28 GB for the 14B bf16 weights).")
        print("Preflight output:")
        print((r.stdout + r.stderr).strip() or "(no output)")
        print("The replay path needs none of that:")
        print("  python3 judge_mistral.py --replay base|v2")
        return False
    print("preflight OK:", r.stdout.strip())
    return True


def run_live(model, seeds, temperature, top_p, max_new_tokens, out_dir):
    if os.path.exists(os.path.expanduser(model)) or \
            model.startswith(("/", ".", "~")):
        # A local path (absolute, ./relative, ~/home, or an existing
        # bare path) must exist. A Hub ID (org/model) is passed through
        # to the scorer, which lets transformers download it.
        if not os.path.exists(os.path.expanduser(model)):
            print(f"ABORT: local model path not found: {model}")
            return 1
    if not preflight():
        return 3
    os.makedirs(out_dir, exist_ok=True)
    # fresh-eval-scorer.py does `from eval_mouse import ...`; the repo
    # root copy is not on its path when run from this directory, so
    # stage the parser under that import name in a temp dir instead of
    # writing eval_mouse.py into the checkout.
    tmp = tempfile.mkdtemp(prefix="ft-mistral-judge-")
    os.symlink(PARSER, os.path.join(tmp, "eval_mouse.py"))
    env = dict(os.environ)
    env["PYTHONPATH"] = tmp + os.pathsep + env.get("PYTHONPATH", "")
    arm = os.path.basename(model.rstrip("/"))
    # Split '<repo>@<revision>' (Hub pins only; local paths untouched).
    model_repo, model_revision = model, None
    if "@" in model and not os.path.exists(os.path.expanduser(model)):
        model_repo, model_revision = model.rsplit("@", 1)
    rev_args = ["--revision", model_revision] if model_revision else []
    print(f"mode: live (model={model}); seeds {seeds}; outputs in {out_dir}")
    fresh_by_seed, held_by_seed = {}, {}
    for seed in seeds:
        fresh_out = os.path.join(out_dir, f"fresh_seed{seed}.json")
        held_out = os.path.join(out_dir, f"held_seed{seed}.json")
        for cmd, out in (
                ([sys.executable, FRESH_SCORER, "--model", model_repo,
                  *rev_args, "--seed", str(seed), "--output", fresh_out,
                  "--cases", FRESH_CASES,
                  "--temperature", str(temperature), "--top_p", str(top_p),
                  "--max_new_tokens", str(max_new_tokens)], fresh_out),
                ([sys.executable, HELD_SCORER, "--model", model_repo,
                  *rev_args, "--seed", str(seed), "--output", held_out,
                  "--eval_file", HELD_CASES,
                  "--temperature", str(temperature), "--top_p", str(top_p),
                  "--max_new_tokens", str(max_new_tokens)], held_out)):
            print(f"running: {' '.join(cmd)}", flush=True)
            r = subprocess.run(cmd, env=env)
            if r.returncode != 0:
                print(f"ABORT: scorer failed (exit {r.returncode}): "
                      f"{' '.join(cmd)}")
                return 1
        with open(fresh_out) as f:
            d = json.load(f)
        fresh_by_seed[seed] = {r["id"]: r["score"] for r in d["results"]
                               if r["score"] is not None}
        with open(held_out) as f:
            d = json.load(f)
        held_by_seed[seed] = {r["id"]: r["score"] for r in d["results"]
                              if r["score"] is not None}
    print_report(arm, fresh_by_seed, held_by_seed)
    print("LIVE RUN COMPLETE. Raw scorer JSONs are in "
          f"{out_dir} (fresh_seed{{0,1,2}}.json, held_seed{{0,1,2}}.json).")
    print("Jokes are unscored programmatically; they need blind human "
          "scoring per fresh-eval/blind-human-scoring-protocol.md.")
    return 0


def main():
    ap = argparse.ArgumentParser(
        description="One judge command for the ft-mistral track: score "
                    "either model (base by Hub ID, v2 by checkpoint path "
                    "or Hub ID) across seeds 0-2 on both eval sets.")
    ap.add_argument("--model",
                    help="HF Hub ID or local path of the model to score "
                         "(live mode). Required unless --replay is given. "
                         "Base today: mistralai/Ministral-3-14B-Instruct-2512-BF16. "
                         "v2: its Hub ID once published (checkpoint is "
                         "Modal-volume-only until then).")
    ap.add_argument("--seeds", type=int, nargs="+", default=[0, 1, 2],
                    help="Seeds to run (default: 0 1 2). Repeat checks of "
                         "the same prompts, not independent examples.")
    ap.add_argument("--replay", choices=["base", "v2"],
                    help="Replay the committed eval JSONs for this arm "
                         "instead of running a model (no GPU/Modal).")
    ap.add_argument("--out-dir", default="/tmp/ft-mistral-judge",
                    help="Where live scorer JSONs land (default: "
                         "/tmp/ft-mistral-judge).")
    ap.add_argument("--temperature", type=float, default=0.0,
                    help="Generation temperature (default 0.0 = greedy, "
                         "as recorded).")
    ap.add_argument("--top_p", type=float, default=0.9,
                    help="Top-p (default 0.9; unused at temperature 0.0).")
    ap.add_argument("--max_new_tokens", type=int, default=512)
    args = ap.parse_args()

    if args.replay and args.model:
        print("NOTE: --model is ignored in --replay mode (the recorded "
              "turns are re-scored, no model is loaded).")
    if not args.replay and not args.model:
        ap.error("--model is required for a live run (or use --replay "
                 "base|v2 to re-score the recorded turns with no model).")

    print("judge_mistral.py — ft-mistral judge "
          "(fresh-eval scorer v3 + held-out scorer)")
    fresh_cases, held_cases = load_eval_files()
    if args.replay:
        return run_replay(args.replay, args.seeds, fresh_cases, held_cases)
    return run_live(args.model, args.seeds, args.temperature, args.top_p,
                    args.max_new_tokens, args.out_dir)


if __name__ == "__main__":
    sys.exit(main())
