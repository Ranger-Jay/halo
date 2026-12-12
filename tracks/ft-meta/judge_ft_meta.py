#!/usr/bin/env python3
"""ONE judge command for ft-meta (Muse Glimmer 30B) — no Modal/private volume.

Mirror of tracks/ft-gemma/judge_ft_gemma.py (created Dec 11, 2026;
this wrapper was missing, only a draft command existed). Runs BOTH
eval kinds (fresh 17 cases / 12 programmatic + held-out narrow 13 /
9 programmatic) x seeds 0-2 for ONE pinned model, greedy temp 0,
then re-scores the files it just produced with the frozen scorers
(fresh-eval-scorer-glimmer.py v3 + eval_mouse_glimmer.py ATEM
parser). Jokes excluded from totals (unscored). --expect-* is an
optional claim check (exit 3 on mismatch); default reports only.

  python3 tracks/ft-meta/judge_ft_meta.py \
    --model jayEngineered/mouse-glimmer-30b-ft-meta@<REVISION> \
    --tag ft-meta-merged --expect-fresh 8,8,8 --expect-heldout 4,4,4
  python3 tracks/ft-meta/judge_ft_meta.py \
    --model meta-models/Muse-Glimmer-30B@1297fd7dfeac4598948a5d15886968435c81c2b7 \
    --tag base-glimmer --expect-fresh 4,4,4 --expect-heldout 3,3,2

GPU host / public Halo image public.ecr.aws/whitecircle/halo:hopper-1.3.0.
'<repo>@<revision>' is split and passed as --model/--revision to the
scorers (revision wiring added Dec 11, scoring logic unchanged).
Modes: --dry-run (hashes + commands, no model), --score-only
--results-dir DIR --tags TAG... (re-score recorded JSONs, no GPU).
IMPORTANT: totals here are RAW scorer-v3 (trained fresh 8/12). The
claimed 7/12 is diagnostic-corrected under the blind protocol
(Bed fresh_mission_01 trained 1->0, no speak call; see
score-matrix-corrected.md). Do not expect 7,7,7 from this command.
"""

import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent

HALO_IMAGE = "public.ecr.aws/whitecircle/halo:hopper-1.3.0"

BASE_MODEL = (
    "meta-models/Muse-Glimmer-30B"
    "@1297fd7dfeac4598948a5d15886968435c81c2b7"
)
BASE_REVISION = "1297fd7dfeac4598948a5d15886968435c81c2b7"

# Eval data pinned by content hash, not by repo revision (same values
# as submission.yaml). The scorers also record the cases hash in every
# fresh output JSON.
FRESH_CASES = "fresh-eval-cases.jsonl"
FRESH_SHA256 = (
    "5196a647986806dddb5584f7efdb9c900688d2015db1bde5bd202b4f5679ca99"
)
NARROW_CASES = "eval_mouse_jobs_narrow.jsonl"
NARROW_SHA256 = (
    "8130903ff7033b0fc9d1dc61487bc08e92094d046afb6c1c93fcd4a85c1d036a"
)

KINDS = ("fresh", "eval13")
SEEDS = [0, 1, 2]
FRESH_N_PROG = 12
HELDOUT_N_PROG = 9

FRESH_SCORER = HERE / "fresh-eval-scorer-glimmer.py"
HELDOUT_SCORER = HERE / "eval_mouse_glimmer.py"

# Verified totals (recomputed from the committed eval JSONs with the
# frozen scorers, Dec 10, 2026; see the rescore script, 0 mismatches).
# The --expect-* flags assert these; the default run reports only.
EXPECTED = {
    "base": {
        "fresh": {0: 4, 1: 4, 2: 4},
        "held": {0: 3, 1: 3, 2: 2},
    },
    "trained": {
        "fresh": {0: 8, 1: 8, 2: 8},
        "held": {0: 4, 1: 4, 2: 4},
    },
}


def sha256(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def split_model_revision(model):
    """Mirror the scorers' load path: 'repo@revision' or a local path."""
    if "@" in model and not model.startswith("/") and not os.path.exists(model):
        repo, revision = model.rsplit("@", 1)
        if repo and revision:
            return repo, revision
    return model, None


def fail(msg):
    print(f"judge: ERROR: {msg}", file=sys.stderr)
    raise SystemExit(2)


def load_jsonl(path):
    with open(path) as f:
        return [json.loads(line) for line in f if line.strip()]


def load_eval_files(cases_dir: Path):
    """Parse both eval sets before any model is touched."""
    fresh_path = cases_dir / FRESH_CASES
    narrow_path = cases_dir / NARROW_CASES
    for path, want, name in ((fresh_path, FRESH_SHA256, "fresh"),
                             (narrow_path, NARROW_SHA256, "held-out narrow")):
        if not path.is_file():
            fail(f"missing {name} eval file: {path}")
        got = sha256(path)
        if got != want:
            fail(f"{name} eval file hash mismatch: {path} is {got}, "
                 f"pinned {want}")
        print(f"judge: {name} eval data OK: {path.name} SHA-256 {got[:12]}...")
    fresh = {c["id"]: c for c in load_jsonl(fresh_path)}
    held = {c["id"]: c for c in load_jsonl(narrow_path)}
    if len(fresh) != 17 or len(held) != 13:
        fail(f"eval counts changed: fresh {len(fresh)} (want 17), "
             f"held-out {len(held)} (want 13)")
    return fresh, held, fresh_path, narrow_path


def parse_expect(text, label):
    """Parse a comma-separated per-seed expectation, e.g. '4,4,4'."""
    if text is None:
        return None
    try:
        vals = [int(x) for x in text.split(",")]
    except ValueError:
        fail(f"--expect-{label} must be comma-separated ints, got {text!r}")
    if len(vals) != len(SEEDS):
        fail(f"--expect-{label} needs one value per seed "
             f"({len(SEEDS)}), got {len(vals)}")
    return vals


def run_scorer(kind, model_repo, model_revision, seed, out_path,
               fresh_path, narrow_path, dry_run=False):
    """Run one frozen scorer exactly as the Modal runner did.

    The repo and revision arrive already split: the scorer gets
    --model <repo> plus --revision <rev> as separate flags, and
    passes revision= to from_pretrained. A None revision (local
    path model) omits the flag entirely.
    """
    model_args = ["--model", model_repo]
    if model_revision is not None:
        model_args += ["--revision", model_revision]
    if kind == "fresh":
        cmd = [sys.executable, str(FRESH_SCORER),
               *model_args, "--seed", str(seed),
               "--output", str(out_path), "--cases", str(fresh_path)]
    else:
        cmd = [sys.executable, str(HELDOUT_SCORER),
               *model_args, "--seed", str(seed),
               "--output", str(out_path), "--eval_file", str(narrow_path)]
    print("judge: " + " ".join(cmd), flush=True)
    if dry_run:
        return
    result = subprocess.run(cmd, check=False)
    if result.returncode != 0:
        fail(f"scorer failed (exit {result.returncode}): "
             f"{kind} seed {seed} model {model}")
    if not out_path.is_file():
        fail(f"scorer exited 0 but wrote no output: {out_path}")


def load_scoring_functions():
    """Load the frozen scoring functions with torch/transformers
    imports stripped, exactly as the rescore script does. No scoring
    logic is reimplemented here."""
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
    exec(compile(load_stripped(HELDOUT_SCORER, drop_after="def main():"),
                 "eval_mouse_glimmer.py", "exec"), eval_mouse_ns)
    for _name in ("eval_mouse", "eval_mouse_glimmer"):
        sys.modules[_name] = type(sys)(_name)
        for _k in ("TOOLS", "extract_tool_calls", "args_match", "norm_arg",
                   "norm_time"):
            setattr(sys.modules[_name], _k, eval_mouse_ns[_k])

    scorer_ns = {}
    exec(compile(load_stripped(FRESH_SCORER, drop_after="def main():"),
                 "fresh-eval-scorer-glimmer.py", "exec"), scorer_ns)
    return scorer_ns["score_item"], scorer_ns["call_matches"], \
        eval_mouse_ns["score_tool_item"]


def fed_after_turn(it, turns, call_matches):
    mocks = it.get("mock_results", [])
    fed = []
    for _resp, calls in turns:
        fed.append(any(call_matches(c, mk["call"])
                       for c in calls for mk in mocks))
    return fed


def score_produced(out_dir: Path, tag, kinds, seeds, fresh_cases,
                   held_cases):
    """Re-score the just-produced JSONs with the frozen functions.

    Returns {"totals": ..., "files": [...], "cases": {...}}. Per-case
    scores are recomputed from the recorded turns/responses, not copied
    from the summaries. Jokes are excluded from every total.
    """
    score_item, call_matches, score_tool_item = load_scoring_functions()
    totals = {"fresh": {}, "held-out": {}}
    files = []
    cases = {}
    for kind in kinds:
        set_name = "fresh" if kind == "fresh" else "held-out"
        n_prog = FRESH_N_PROG if kind == "fresh" else HELDOUT_N_PROG
        for seed in seeds:
            fname = (f"{tag}_fresh_seed{seed}.json" if kind == "fresh"
                     else f"{tag}_seed{seed}.json")
            path = out_dir / fname
            if not path.is_file():
                fail(f"missing scorer output to score: {path}")
            d = json.loads(path.read_text())
            per_case = {}
            for r in d["results"]:
                if r["category"] == "jokes":
                    continue
                if kind == "fresh":
                    it = fresh_cases[r["id"]]
                    turns = [(t["response"], t["calls"]) for t in r["turns"]]
                    out = score_item(it, turns,
                                     fed_after_turn(it, turns, call_matches),
                                     "judge", seed)
                    if out["score"] != r["score"] or \
                            out["detail"] != r["detail"]:
                        fail(f"{fname} {r['id']}: recorded score "
                             f"{r['score']} {r['detail']!r} does not "
                             f"re-score to {out['score']} {out['detail']!r}")
                    per_case[r["id"]] = out["score"]
                else:
                    score, detail = score_tool_item(
                        held_cases[r["id"]], r["response"],
                        r["tool_calls_parsed"])
                    if score != r["score"] or detail != r["detail"]:
                        fail(f"{fname} {r['id']}: recorded score "
                             f"{r['score']} {r['detail']!r} does not "
                             f"re-score to {score} {detail!r}")
                    per_case[r["id"]] = score
            if len(per_case) != n_prog:
                fail(f"{fname}: scored {len(per_case)} programmatic "
                     f"cases, expected {n_prog}")
            total = sum(per_case.values())
            if d["summary"]["programmatic_total"] != f"{total}/{n_prog}":
                fail(f"{fname}: summary total drift "
                     f"({d['summary']['programmatic_total']} vs "
                     f"{total}/{n_prog})")
            totals[set_name][seed] = total
            files.append({"kind": kind, "seed": seed, "path": str(path),
                          "sha256": sha256(path),
                          "programmatic_total": f"{total}/{n_prog}",
                          "cases_sha256": d["summary"].get("cases_sha256")})
            cases.setdefault(set_name, {})[seed] = dict(sorted(per_case.items()))
            print(f"judge: {set_name} seed {seed}: {total}/{n_prog} "
                  f"(re-scored, 0 mismatches)", flush=True)
    return {"totals": totals, "files": files, "cases": cases}


def write_report(out_dir: Path, report):
    (out_dir / "judge-report.json").write_text(
        json.dumps(report, indent=1) + "\n")

    def table(set_name, n_prog):
        cases = sorted({c for s in report["cases"][set_name].values()
                        for c in s})
        seeds = sorted(report["totals"][set_name].keys())
        lines = [f"| Case | {' | '.join(f'seed {s}' for s in seeds)} |",
                 "|" + "---|" * (len(seeds) + 1)]
        for case in cases:
            vals = [str(report["cases"][set_name][s][case])
                    for s in seeds]
            lines.append(f"| {case} | {' | '.join(vals)} |")
        lines.append(f"| TOTAL /{n_prog} | "
                     + " | ".join(str(report["totals"][set_name][s])
                                  for s in seeds) + " |")
        return "\n".join(lines)

    def totals_line(set_name, n_prog):
        seeds = sorted(report["totals"][set_name].keys())
        return ", ".join(f"seed {s} "
                         f"{report['totals'][set_name][s]}/{n_prog}"
                         for s in seeds)

    md = f"""# ft-meta judge report — {report["tag"]}

Model: `{report["model"]}`
Image: `{HALO_IMAGE}`
Fresh scorer: v3 (fresh-eval-scorer-glimmer.py); held-out scorer:
eval_mouse_glimmer.py (ATEM parser). Jokes excluded from every total
(5 fresh + 4 held-out, unscored, pending blind human scoring). Seeds
are greedy repeats, not independent examples.

## Totals (re-scored from the scorer outputs listed below)

- Fresh (12 programmatic cases): {totals_line("fresh", FRESH_N_PROG)}.
- Held-out (9 programmatic cases): {totals_line("held-out", HELDOUT_N_PROG)}.

## Fresh set — per-case, per-seed (automatic scorer v3)

{table("fresh", FRESH_N_PROG)}

## Held-out set — per-case, per-seed (patched parser)

{table("held-out", HELDOUT_N_PROG)}

## Sources

"""
    for f in report["files"]:
        md += (f"- {f['kind']} seed {f['seed']}: `{f['path']}` "
               f"SHA-256 `{f['sha256']}` (cases SHA-256 "
               f"`{f['cases_sha256']}`)\n")
    md += f"""
These totals were re-scored from the scorer outputs listed above,
{report.get("files_note", "which this run produced")}. They were NOT
asserted against the raw-v3 4/12 -> 8/12 (claimed diagnostic-corrected 7/12, see docstring); if
--expect-* flags were given, a mismatch is reported below instead of
silently passing.
"""
    if report.get("claim_check"):
        md += f"\nClaim check: {report['claim_check']}\n"
    (out_dir / "judge-report.md").write_text(md)


def main(argv=None):
    ap = argparse.ArgumentParser(
        description="One judge command for ft-meta: run both eval kinds "
        "x seeds 0-2 for one pinned model in the public Halo image, "
        "then re-score the files just produced.")
    ap.add_argument("--model", default=None,
                    help="pinned model: '<repo>@<revision>' (Hub) or a "
                    "local path. Placeholders ('<...>') are refused.")
    ap.add_argument("--tag", default=None,
                    help="output tag, e.g. base-glimmer or ft-meta-merged")
    ap.add_argument("--kinds", nargs="+", choices=list(KINDS),
                    default=list(KINDS))
    ap.add_argument("--seeds", nargs="+", type=int, default=list(SEEDS))
    ap.add_argument("--cases-dir", default=str(HERE / "eval_inputs"),
                    help="directory holding the two eval JSONL files "
                    "(default: tracks/ft-meta/eval_inputs)")
    ap.add_argument("--out-dir", default=None,
                    help="where scorer outputs + judge report go "
                    "(default: judge-output/<tag>)")
    ap.add_argument("--expect-fresh", default=None,
                    help="optional claim check: per-seed fresh totals, "
                    "e.g. '4,4,4'. Mismatch exits 3; default: report only.")
    ap.add_argument("--expect-heldout", default=None,
                    help="optional claim check: per-seed held-out totals, "
                    "e.g. '3,3,2'. Mismatch exits 3; default: report only.")
    ap.add_argument("--dry-run", action="store_true",
                    help="validate args + eval-data hashes and print the "
                    "scorer commands; load no model, write no outputs.")
    ap.add_argument("--score-only", action="store_true",
                    help="skip the model runs; re-score scorer-output JSONs "
                    "already in --results-dir (no GPU needed).")
    ap.add_argument("--results-dir", default=None,
                    help="with --score-only: directory holding the "
                    "scorer-output JSONs.")
    ap.add_argument("--tags", nargs="+", default=None,
                    help="with --score-only: one tag per model to score "
                    "(default: --tag).")
    args = ap.parse_args(argv)

    fresh_cases, held_cases, fresh_path, narrow_path = load_eval_files(
        Path(args.cases_dir))

    if args.score_only:
        tags = args.tags or ([args.tag] if args.tag else None)
        if not tags or not args.results_dir:
            fail("--score-only needs --results-dir and --tag/--tags")
        res_dir = Path(args.results_dir)
        report = {"model": "n/a (score-only: no model run)",
                  "tag": "+".join(tags), "mode": "score-only",
                  "totals": {}, "files": [], "cases": {},
                  "files_note": "which were scored from --results-dir "
                  "(no model was run in this mode)"}
        for tag in tags:
            scored = score_produced(res_dir, tag, args.kinds, args.seeds,
                                    fresh_cases, held_cases)
            for set_name in ("fresh", "held-out"):
                report["totals"].setdefault(set_name, {})[tag] = \
                    scored["totals"][set_name]
            report["files"] += scored["files"]
            for set_name in ("fresh", "held-out"):
                report["cases"].setdefault(set_name, {}).update(
                    {f"{tag}/seed{s}": scored["cases"][set_name][s]
                     for s in args.seeds})
        if len(tags) == 1:
            report["totals"] = {s: report["totals"][s][tags[0]]
                                for s in ("fresh", "held-out")}
            report["cases"] = {
                s: {seed: report["cases"][s][f"{tags[0]}/seed{seed}"]
                    for seed in args.seeds}
                for s in ("fresh", "held-out")}
            report["tag"] = tags[0]
            out_dir = Path(args.out_dir) if args.out_dir else res_dir
            out_dir.mkdir(parents=True, exist_ok=True)
            write_report(out_dir, report)
        else:
            out_dir = Path(args.out_dir) if args.out_dir else res_dir
            out_dir.mkdir(parents=True, exist_ok=True)
            (out_dir / "judge-report.json").write_text(
                json.dumps(report, indent=1) + "\n")
        print(f"judge: scored {len(report['files'])} files from {res_dir}")
        for set_name in ("fresh", "held-out"):
            print(f"judge: {set_name}: {report['totals'][set_name]}")
        return 0

    if not args.model or not args.tag:
        fail("--model and --tag are required (or use --score-only)")
    if "<" in args.model or ">" in args.model:
        fail(f"model id still has a placeholder: {args.model!r}. "
             "Fill in <HF-ACCOUNT> and <CHECKPOINT-REVISION> from the "
             "published Hugging Face repos first (see submission.yaml "
             "pin block); nothing is invented here.")
    model_id, model_revision = split_model_revision(args.model)
    if "@" in args.model and not model_revision:
        fail(f"model id has '@' but no usable revision: {args.model!r}")
    if model_revision and len(model_revision) != 40:
        print(f"judge: WARNING: revision {model_revision!r} is not a "
              "40-char commit SHA; continuing, but a judge should pin "
              "the exact published revision.", flush=True)

    for scorer in (FRESH_SCORER, HELDOUT_SCORER):
        if not scorer.is_file():
            fail(f"missing scorer script: {scorer}")

    out_dir = (Path(args.out_dir) if args.out_dir
               else Path("judge-output") / args.tag)
    if not args.dry_run:
        out_dir.mkdir(parents=True, exist_ok=True)

    expect_fresh = parse_expect(args.expect_fresh, "fresh")
    expect_heldout = parse_expect(args.expect_heldout, "heldout")
    if expect_fresh is not None and "fresh" not in args.kinds:
        fail("--expect-fresh given but fresh not in --kinds")
    if expect_heldout is not None and "eval13" not in args.kinds:
        fail("--expect-heldout given but eval13 not in --kinds")

    print(f"judge: model {args.model} (revision {model_revision})", flush=True)
    print(f"judge: image {HALO_IMAGE}; kinds {args.kinds}; "
          f"seeds {args.seeds}; out {out_dir}", flush=True)
    if args.dry_run:
        print("judge: dry run — no model loaded, no outputs written",
              flush=True)
    for kind in args.kinds:
        for seed in args.seeds:
            fname = (f"{args.tag}_fresh_seed{seed}.json" if kind == "fresh"
                     else f"{args.tag}_seed{seed}.json")
            run_scorer(kind, model_id, model_revision, seed,
                       out_dir / fname, fresh_path, narrow_path,
                       dry_run=args.dry_run)
    if args.dry_run:
        print("judge: dry run OK — commands above are what would run")
        return 0

    scored = score_produced(out_dir, args.tag, args.kinds, args.seeds,
                            fresh_cases, held_cases)
    report = {"model": args.model, "tag": args.tag, "mode": "judge",
              "image": HALO_IMAGE,
              "totals": scored["totals"], "files": scored["files"],
              "cases": scored["cases"],
              "files_note": "which this run produced"}

    claim_check = None
    mismatches = []
    if expect_fresh is not None:
        for i, seed in enumerate(args.seeds):
            got = scored["totals"]["fresh"][seed]
            if got != expect_fresh[i]:
                mismatches.append(
                    f"fresh seed {seed}: got {got}/12, "
                    f"expected {expect_fresh[i]}/12")
    if expect_heldout is not None:
        for i, seed in enumerate(args.seeds):
            got = scored["totals"]["held-out"][seed]
            if got != expect_heldout[i]:
                mismatches.append(
                    f"held-out seed {seed}: got {got}/9, "
                    f"expected {expect_heldout[i]}/9")
    if mismatches:
        claim_check = ("MISMATCH with the filed claim: "
                       + "; ".join(mismatches)
                       + ". The totals above are what this run produced; "
                       "the filed claim did not reproduce.")
        print(f"judge: CLAIM CHECK FAILED: {claim_check}", file=sys.stderr)
    elif expect_fresh is not None or expect_heldout is not None:
        claim_check = "MATCH: computed totals equal the expected totals."
        print(f"judge: {claim_check}", flush=True)
    report["claim_check"] = claim_check
    write_report(out_dir, report)

    print(f"judge: fresh per seed: "
          f"{[scored['totals']['fresh'][s] for s in args.seeds]}/12; "
          f"held-out per seed: "
          f"{[scored['totals']['held-out'][s] for s in args.seeds]}/9",
          flush=True)
    print(f"judge: report written to {out_dir}/judge-report.json "
          f"and judge-report.md", flush=True)
    return 3 if mismatches else 0


if __name__ == "__main__":
    raise SystemExit(main())
