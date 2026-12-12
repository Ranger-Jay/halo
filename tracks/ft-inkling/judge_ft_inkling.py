#!/usr/bin/env python3
"""ONE judge command for ft-inkling (Inkling-2-Mini LoRA adapter) — Dec 11, 2026.

Created because ft-inkling had no packaged judge command (only the
Modal volume launcher eval_ft_inkling.py). Mirrors the recorded eval
exactly: eval_mouse_inkling.py single-turn on BOTH sets (held-out
narrow 13 / 9 programmatic + fresh 17 / 12 programmatic; note the
recorded fresh arm did NOT use the multi-turn v3 scorer), seeds 0-2,
greedy temp 0. Jokes excluded (unscored). Recorded: base narrow 2/9
fresh 6/12; trained narrow 4/9 fresh 6/12, every seed.

  python3 tracks/ft-inkling/judge_ft_inkling.py \\
    --model jayEngineered/mouse-inkling2-mini-boons-lora@a328228a7af65c3bc10754783fde170782190edb \\
    --tag inkling-trained --expect-narrow 4,4,4 --expect-fresh 6,6,6
  python3 tracks/ft-inkling/judge_ft_inkling.py \\
    --model thinkingmachines/Inkling-2-Mini@fcd43a4241eb71e9f56f5f4d4bb125438cc613d9 \\
    --tag inkling-base --expect-narrow 2,2,2 --expect-fresh 6,6,6

Adapter handling: the scorer snapshots the pinned adapter repo,
reads base_model_name_or_path from adapter_config.json, loads the
base at --base-revision (default fcd43a42..., the revision recorded
in the published adapter_config.json; current base main differs)
and attaches the adapter; processor from the base, as recorded.
GPU host / public Halo image, clean checkout, no Modal/private volume.
Modes: --dry-run; --replay base|trained (re-score evals/*.json turns
with the frozen score_tool_item, no GPU).
"""
import argparse, hashlib, json, os, re, subprocess, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
FRESH_CASES = ROOT / "fresh-eval" / "fresh-eval-cases.jsonl"
NARROW_CASES = ROOT / "data" / "eval_mouse_jobs_narrow.jsonl"
HASHES = {FRESH_CASES: "5196a647986806dddb5584f7efdb9c900688d2015db1bde5bd202b4f5679ca99",
          NARROW_CASES: "8130903ff7033b0fc9d1dc61487bc08e92094d046afb6c1c93fcd4a85c1d036a"}
SCORER = HERE / "eval_mouse_inkling.py"
BASE_REVISION = "fcd43a4241eb71e9f56f5f4d4bb125438cc613d9"
SEEDS = [0, 1, 2]
EXPECTED = {"base": {"narrow": 2, "fresh": 6}, "trained": {"narrow": 4, "fresh": 6}}
SETS = {"narrow": (NARROW_CASES, 13, 9), "fresh": (FRESH_CASES, 17, 12)}


def sha256(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def fail(m): print(f"judge: ERROR: {m}", file=sys.stderr); raise SystemExit(2)


def load_cases():
    out = {}
    for name, (path, n, _prog) in SETS.items():
        if not path.is_file(): fail(f"missing {path}")
        got = sha256(path)
        if got != HASHES[path]: fail(f"{name} hash {got} != pinned {HASHES[path]}")
        cases = {c["id"]: c for c in
                 (json.loads(l) for l in path.read_text().splitlines() if l.strip())}
        if len(cases) != n: fail(f"{name} count {len(cases)} != {n}")
        print(f"judge: {name} eval data OK SHA-256 {got[:12]}...")
        out[name] = cases
    return out


def split_model(model):
    if "@" in model and not os.path.exists(os.path.expanduser(model)):
        repo, rev = model.rsplit("@", 1)
        if repo and rev: return repo, rev
    return model, None


def load_scoring():
    import numpy  # noqa
    src = SCORER.read_text().split("def main():")[0]
    src = re.sub(r"^import torch.*$", "", src, flags=re.M)
    src = re.sub(r"^from PIL import.*$", "", src, flags=re.M)
    src = re.sub(r"^from transformers import.*$", "", src, flags=re.M)
    ns = {}; exec(compile(src, "eval_mouse_inkling.py", "exec"), ns)
    return ns["score_tool_item"]


def rescore_file(path, cases, prog, score_tool_item):
    d = json.loads(Path(path).read_text()); per = {}
    for r in d["results"]:
        if r["category"] == "jokes": continue
        score, detail = score_tool_item(cases[r["id"]], r["response"],
                                        r["tool_calls_parsed"])
        if score != r["score"] or detail != r["detail"]:
            fail(f"{path} {r['id']}: recorded {r['score']} {r['detail']!r} "
                 f"!= re-scored {score} {detail!r}")
        per[r["id"]] = score
    if len(per) != prog: fail(f"{path}: {len(per)} programmatic != {prog}")
    total = sum(per.values())
    if d["summary"]["programmatic_total"] != f"{total}/{prog}":
        fail(f"{path}: summary drift {d['summary']['programmatic_total']} vs {total}/{prog}")
    return total, per


def write_report(out_dir, report):
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "judge-report.json").write_text(json.dumps(report, indent=1) + "\n")
    lines = [f"# ft-inkling judge report — {report['tag']}", "",
             f"Model: `{report['model']}`  Mode: {report['mode']}",
             "Single-turn eval_mouse_inkling.py (as recorded; fresh arm "
             "is not multi-turn v3). Jokes unscored. Greedy temp 0.", ""]
    for name in ("narrow", "fresh"):
        prog = SETS[name][2]
        for seed in sorted(report["totals"][name], key=int):
            lines.append(f"- {name} seed {seed}: {report['totals'][name][seed]}/{prog} "
                         f"{report['cases'][name][seed]}")
    if report.get("claim_check"): lines += ["", f"Claim check: {report['claim_check']}"]
    lines += ["", "Sources:"] + [f"- `{f['path']}` SHA-256 `{f['sha256']}`"
                                  for f in report["files"]]
    (out_dir / "judge-report.md").write_text("\n".join(lines) + "\n")


def collect(files_by_set, cases, score_tool_item):
    totals, per_seed, files = {}, {}, []
    for name, seed_files in files_by_set.items():
        prog = SETS[name][2]; totals[name] = {}; per_seed[name] = {}
        for seed, f in seed_files:
            total, per = rescore_file(f, cases[name], prog, score_tool_item)
            totals[name][str(seed)] = total
            per_seed[name][str(seed)] = dict(sorted(per.items()))
            files.append({"path": str(f), "sha256": sha256(f)})
            print(f"judge: {name} seed {seed}: {total}/{prog} (re-scored, 0 mismatches)")
    return totals, per_seed, files


def main(argv=None):
    ap = argparse.ArgumentParser(description="ft-inkling judge: narrow+fresh x seeds 0-2.")
    ap.add_argument("--model"); ap.add_argument("--tag")
    ap.add_argument("--base-revision", default=BASE_REVISION)
    ap.add_argument("--seeds", nargs="+", type=int, default=SEEDS)
    ap.add_argument("--out-dir")
    ap.add_argument("--expect-narrow"); ap.add_argument("--expect-fresh")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--replay", choices=["base", "trained"])
    args = ap.parse_args(argv)
    cases = load_cases()
    score_tool_item = None if args.dry_run else load_scoring()

    if args.replay:
        files_by_set = {name: [(s, HERE / "evals" / f"inkling-{args.replay}-{name}_seed{s}.json")
                               for s in args.seeds] for name in SETS}
        for name, sfs in files_by_set.items():
            for _s, f in sfs:
                if not f.is_file(): fail(f"missing recorded {f}")
        totals, per_seed, files = collect(files_by_set, cases, score_tool_item)
        for name in SETS:
            for s in args.seeds:
                if totals[name][str(s)] != EXPECTED[args.replay][name]:
                    fail(f"replay {name} seed {s}: {totals[name][str(s)]} != recorded "
                         f"{EXPECTED[args.replay][name]}")
        out = Path(args.out_dir) if args.out_dir else Path("judge-output") / f"ft-inkling-replay-{args.replay}"
        write_report(out, {"model": f"recorded inkling-{args.replay} (replay, no model run)",
                           "tag": f"ft-inkling-replay-{args.replay}", "mode": "replay",
                           "totals": totals, "cases": per_seed, "files": files,
                           "claim_check": "MATCH recorded totals."})
        print(f"judge: REPLAY VERIFIED; report in {out}")
        return 0

    if not args.model or not args.tag: fail("--model and --tag required (or --replay)")
    if "<" in args.model: fail(f"placeholder in model: {args.model!r}")
    repo, rev = split_model(args.model)
    out = Path(args.out_dir) if args.out_dir else Path("judge-output") / args.tag
    if not args.dry_run: out.mkdir(parents=True, exist_ok=True)
    for name, (path, _n, _p) in SETS.items():
        for seed in args.seeds:
            cmd = [sys.executable, str(SCORER), "--model", repo,
                   *(["--revision", rev] if rev else []),
                   "--base-revision", args.base_revision,
                   "--seed", str(seed),
                   "--output", str(out / f"{args.tag}_{name}_seed{seed}.json"),
                   "--eval_file", str(path)]
            print("judge: " + " ".join(cmd), flush=True)
            if args.dry_run: continue
            r = subprocess.run(cmd)
            if r.returncode != 0: fail(f"scorer failed {name} seed {seed} exit {r.returncode}")
    if args.dry_run:
        print("judge: dry run OK"); return 0
    files_by_set = {name: [(s, out / f"{args.tag}_{name}_seed{s}.json")
                           for s in args.seeds] for name in SETS}
    totals, per_seed, files = collect(files_by_set, cases, score_tool_item)
    claim, rc, bad = None, 0, []
    for name, exp_text in (("narrow", args.expect_narrow), ("fresh", args.expect_fresh)):
        if not exp_text: continue
        exp = [int(x) for x in exp_text.split(",")]
        if len(exp) != len(args.seeds): fail(f"--expect-{name} needs one value per seed")
        bad += [f"{name} seed {s}: got {totals[name][str(s)]} expected {e}"
                for s, e in zip(args.seeds, exp) if totals[name][str(s)] != e]
    if args.expect_narrow or args.expect_fresh:
        claim = ("MISMATCH: " + "; ".join(bad)) if bad else "MATCH expected totals."
        rc = 3 if bad else 0
        print(f"judge: claim check: {claim}")
    write_report(out, {"model": args.model, "tag": args.tag, "mode": "judge",
                       "base_revision": args.base_revision,
                       "totals": totals, "cases": per_seed, "files": files,
                       "claim_check": claim})
    print(f"judge: report in {out}/judge-report.json")
    return rc


if __name__ == "__main__":
    raise SystemExit(main())
