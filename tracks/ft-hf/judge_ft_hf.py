#!/usr/bin/env python3
"""ONE judge command for ft-hf (Qwen3-VL-8B Boons distill) — Dec 11, 2026.

Created because ft-hf had no packaged judge command (only the Modal
volume launcher eval_ft_hf_modal.py). Scope = the claimed eval: the
17-case fresh set (12 programmatic + 5 jokes) x seeds 0-2, greedy
temp 0, frozen scorer v3 (fresh-eval/fresh-eval-scorer.py, parser
eval_mouse.py at repo root). Jokes are NOT programmatic-scored here;
the /17 headline (base 8.67 -> distill 10.33) includes blind joke
scoring and cannot be reproduced by this command alone. This judge
reports the programmatic /12 (recorded: base 9/12, distill 9/12,
every seed) and preserves joke turns for blind scoring.

  python3 tracks/ft-hf/judge_ft_hf.py \\
    --model jayEngineered/mouse-qwen3vl-8b-boons-distill@ed53c4025511e920803429fababbc6cc5625ecd2 \\
    --tag ft-hf-distill --expect-fresh 9,9,9
  python3 tracks/ft-hf/judge_ft_hf.py \\
    --model Qwen/Qwen3-VL-8B-Instruct@0c351dd01ed87e9c1b53cbc748cba10e6187ff3b \\
    --tag ft-hf-base --expect-fresh 9,9,9

GPU host / public Halo image public.ecr.aws/whitecircle/halo:hopper-1.3.0,
clean checkout, no Modal/private volume. '<repo>@<revision>' is split
and passed as --model/--revision (wiring added Dec 11, scoring logic
unchanged). Modes: --dry-run; --replay base|distill (re-score the
recorded fresh-eval/runs-8b scorer.json turns, no GPU).
"""
import argparse, hashlib, json, os, re, subprocess, sys, tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
FRESH_CASES = ROOT / "fresh-eval" / "fresh-eval-cases.jsonl"
FRESH_SHA256 = "5196a647986806dddb5584f7efdb9c900688d2015db1bde5bd202b4f5679ca99"
SCORER = ROOT / "fresh-eval" / "fresh-eval-scorer.py"
PARSER = ROOT / "eval_mouse.py"
SEEDS = [0, 1, 2]
EXPECTED = {"base": {0: 9, 1: 9, 2: 9}, "distill": {0: 9, 1: 9, 2: 9}}


def sha256(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def fail(m): print(f"judge: ERROR: {m}", file=sys.stderr); raise SystemExit(2)


def load_cases():
    if not FRESH_CASES.is_file(): fail(f"missing {FRESH_CASES}")
    got = sha256(FRESH_CASES)
    if got != FRESH_SHA256: fail(f"fresh cases hash {got} != pinned {FRESH_SHA256}")
    print(f"judge: fresh eval data OK SHA-256 {got[:12]}...")
    cases = {c["id"]: c for c in
             (json.loads(l) for l in FRESH_CASES.read_text().splitlines() if l.strip())}
    if len(cases) != 17: fail(f"fresh count {len(cases)} != 17")
    return cases


def split_model(model):
    if "@" in model and not os.path.exists(os.path.expanduser(model)):
        repo, rev = model.rsplit("@", 1)
        if repo and rev: return repo, rev
    return model, None


def load_scoring():
    import numpy  # noqa
    def stripped(path):
        src = Path(path).read_text().split("def main():")[0]
        src = re.sub(r"^import torch.*$", "", src, flags=re.M)
        src = re.sub(r"^from PIL import.*$", "", src, flags=re.M)
        src = re.sub(r"^from transformers import.*$", "", src, flags=re.M)
        return src
    ns = {}; exec(compile(stripped(PARSER), "eval_mouse.py", "exec"), ns)
    sys.modules["eval_mouse"] = type(sys)("eval_mouse")
    for k in ("TOOLS", "extract_tool_calls", "args_match", "norm_arg", "norm_time"):
        setattr(sys.modules["eval_mouse"], k, ns[k])
    sns = {}; exec(compile(stripped(SCORER), "fresh-eval-scorer.py", "exec"), sns)
    return sns["score_item"], sns["call_matches"]


def rescore_file(path, cases, score_item, call_matches):
    d = json.loads(Path(path).read_text())
    per = {}
    for r in d["results"]:
        if r["category"] == "jokes": continue
        it = cases[r["id"]]
        turns = [(t["response"], t["calls"]) for t in r["turns"]]
        mocks = it.get("mock_results", [])
        fed = [any(call_matches(c, mk["call"]) for c in calls for mk in mocks)
               for _resp, calls in turns]
        out = score_item(it, turns, fed, "judge", r.get("seed", 0))
        if out["score"] != r["score"] or out["detail"] != r["detail"]:
            fail(f"{path} {r['id']}: recorded {r['score']} {r['detail']!r} "
                 f"!= re-scored {out['score']} {out['detail']!r}")
        per[r["id"]] = out["score"]
    if len(per) != 12: fail(f"{path}: {len(per)} programmatic != 12")
    total = sum(per.values())
    if d["summary"]["programmatic_total"] != f"{total}/12":
        fail(f"{path}: summary drift {d['summary']['programmatic_total']} vs {total}/12")
    return total, per, d


def write_report(out_dir, report):
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "judge-report.json").write_text(json.dumps(report, indent=1) + "\n")
    lines = [f"# ft-hf judge report — {report['tag']}", "",
             f"Model: `{report['model']}`  Mode: {report['mode']}",
             "Fresh 17 cases, programmatic /12 (5 jokes unscored here; "
             "/17 headline needs blind joke scoring). Greedy temp 0, "
             "seeds are repeats.", ""]
    for seed in sorted(report["totals"], key=int):
        lines.append(f"- seed {seed}: {report['totals'][seed]}/12 "
                     f"{report['cases'][seed]}")
    if report.get("claim_check"): lines += ["", f"Claim check: {report['claim_check']}"]
    lines += ["", "Sources:"] + [f"- `{f['path']}` SHA-256 `{f['sha256']}`"
                                  for f in report["files"]]
    (out_dir / "judge-report.md").write_text("\n".join(lines) + "\n")


def main(argv=None):
    ap = argparse.ArgumentParser(description="ft-hf judge: fresh 17 x seeds 0-2, scorer v3.")
    ap.add_argument("--model"); ap.add_argument("--tag")
    ap.add_argument("--seeds", nargs="+", type=int, default=SEEDS)
    ap.add_argument("--out-dir")
    ap.add_argument("--expect-fresh", help="e.g. '9,9,9'; mismatch exits 3")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--replay", choices=["base", "distill"],
                    help="re-score recorded runs-8b turns (no GPU)")
    args = ap.parse_args(argv)
    cases = load_cases()
    score_item, call_matches = (None, None) if args.dry_run else load_scoring()

    if args.replay:
        totals, per_seed, files = {}, {}, []
        for seed in args.seeds:
            hits = sorted((ROOT / "fresh-eval" / "runs-8b").glob(
                f"{args.replay}-8b_seed{seed}_*/scorer.json"))
            if len(hits) != 1: fail(f"replay {args.replay} seed {seed}: {hits}")
            total, per, _ = rescore_file(hits[0], cases, score_item, call_matches)
            if total != EXPECTED[args.replay][seed]:
                fail(f"replay {args.replay} seed {seed}: {total}/12 != "
                     f"recorded {EXPECTED[args.replay][seed]}/12")
            totals[str(seed)] = total; per_seed[str(seed)] = dict(sorted(per.items()))
            files.append({"path": str(hits[0]), "sha256": sha256(hits[0])})
            print(f"judge: replay {args.replay} seed {seed}: {total}/12 (0 mismatches)")
        out = Path(args.out_dir) if args.out_dir else Path("judge-output") / f"ft-hf-replay-{args.replay}"
        write_report(out, {"model": f"recorded {args.replay}-8b (replay, no model run)",
                           "tag": f"ft-hf-replay-{args.replay}", "mode": "replay",
                           "totals": totals, "cases": per_seed, "files": files,
                           "claim_check": "MATCH recorded programmatic totals."})
        print(f"judge: REPLAY VERIFIED; report in {out}")
        return 0

    if not args.model or not args.tag: fail("--model and --tag required (or --replay)")
    if "<" in args.model: fail(f"placeholder in model: {args.model!r}")
    repo, rev = split_model(args.model)
    out = Path(args.out_dir) if args.out_dir else Path("judge-output") / args.tag
    if not args.dry_run: out.mkdir(parents=True, exist_ok=True)
    tmp = tempfile.mkdtemp(prefix="ft-hf-judge-")
    os.symlink(PARSER, os.path.join(tmp, "eval_mouse.py"))
    env = dict(os.environ); env["PYTHONPATH"] = tmp + os.pathsep + env.get("PYTHONPATH", "")
    for seed in args.seeds:
        cmd = [sys.executable, str(SCORER), "--model", repo,
               *(["--revision", rev] if rev else []),
               "--seed", str(seed), "--output", str(out / f"{args.tag}_fresh_seed{seed}.json"),
               "--cases", str(FRESH_CASES)]
        print("judge: " + " ".join(cmd), flush=True)
        if args.dry_run: continue
        r = subprocess.run(cmd, env=env)
        if r.returncode != 0: fail(f"scorer failed seed {seed} exit {r.returncode}")
    if args.dry_run:
        print("judge: dry run OK"); return 0
    totals, per_seed, files = {}, {}, []
    for seed in args.seeds:
        f = out / f"{args.tag}_fresh_seed{seed}.json"
        total, per, _ = rescore_file(f, cases, score_item, call_matches)
        totals[str(seed)] = total; per_seed[str(seed)] = dict(sorted(per.items()))
        files.append({"path": str(f), "sha256": sha256(f)})
        print(f"judge: fresh seed {seed}: {total}/12 (re-scored, 0 mismatches)")
    claim = None; rc = 0
    if args.expect_fresh:
        exp = [int(x) for x in args.expect_fresh.split(",")]
        if len(exp) != len(args.seeds): fail("--expect-fresh needs one value per seed")
        bad = [f"seed {s}: got {totals[str(s)]}/12 expected {e}/12"
               for s, e in zip(args.seeds, exp) if totals[str(s)] != e]
        claim = ("MISMATCH: " + "; ".join(bad)) if bad else "MATCH expected totals."
        rc = 3 if bad else 0
        print(f"judge: claim check: {claim}")
    write_report(out, {"model": args.model, "tag": args.tag, "mode": "judge",
                       "totals": totals, "cases": per_seed, "files": files,
                       "claim_check": claim})
    print(f"judge: report in {out}/judge-report.json")
    return rc


if __name__ == "__main__":
    raise SystemExit(main())
