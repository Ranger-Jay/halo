# Submission

## Track

- Track: opt-meta
- Model: unsloth/Muse-Spark-Open-816B-A42B (revision 49cade7b0c6ed297f0434229ac67eea5f9ae1220)
- Category (optimization tracks): tokenization
- Reference row (optimization tracks): muse-spark-open-tokenization-cpu16
- Best-use tracks: modal, lovable
- Team lead: @Ranger-Jay
- Branch of the public fork that holds the final code: opt-meta
- Writeup: https://spark-token-speed-ledger.lovable.app/
- X post: none (optional for optimization tracks, skipped)

## Platforms used

Modal (CPU measurement host, 16 pinned CPUs, no GPU used, hackathon credits, $0 billed in workspace snapshots), Lovable (public writeup page).

---

# opt-meta: Spark CPU tokenization speedup, preregistered rerun

**Track:** White Circle Halo, `opt-meta`. **Status:** final_review true in the final commit of this branch.
**Model:** `unsloth/Muse-Spark-Open-816B-A42B`, revision `49cade7b0c6ed297f0434229ac67eea5f9ae1220`
**Base commit:** `85b2d5569cf63d621ebe72243f0675e353854675`
**Head commit:** `b67ef2483a1e88277265d68bd943efa208ebd31a` (the code commits on this branch)

## What changed and why

The tokenization stage groups raw-text inputs into larger batches before invoking the tokenizer, instead of tokenizing small groups one at a time. The tokenizer and its settings are unchanged; only the batching wrapper changed. This entry is one preregistered rerun of that wrapper on the exact Spark row, frozen before dispatch, one attempt, no retry.

## Result

Median of 3 repeats: 3,403,112.6 -> 3,626,161.6 text-tokens/s = gain 1.0655 (+6.55%), noise margin 6.04%, clearance 0.52 percentage points (exact gain 6.554%, exact margin 6.038%, exact clearance 0.516 percentage points), 1 point outside noise. CPU only, 16 pinned CPUs, 1 warm-up plus 3 interleaved repeats per side. Checks pass: inputs, batch_digests, cold_launches, whole_launch. kit_modified=false.

Narrow pass on this exact row, not a general speedup. Dec 9 +23.09% is not pooled or headlined. Same-family Glimmer clean rerun raw -16.6%, margin 20.83%, kit gain 1.000, dropped and disclosed.

Receipt note: the run receipt reads `head.modified: true`, changes_sha256 `624875dfcdc35eaa073b2d00e45b96daf2d1da33490312df5ce151cd9b8e906e`, the frozen expected value from two tracked symlinks pointing outside the measured code being omitted on upload. We do not claim the whole checkout was clean; the measured code matched the committed head tree.

## How to reproduce

```bash
python scripts/benchmarks/reference/compare.py measure muse-spark-open-tokenization-cpu16
```

CPU only, 16 pinned CPUs, no GPU. About 9.1 minutes for the measured command.

## What it builds on

Nothing.

## Limits

Narrow exact-row result only. Three repeats on one pinned sample, not independent data. Glimmer row was negative within noise and dropped. run.hardware is blank because no GPU was used and no template GPU type applies.

## Acknowledgment

- Rules read and accepted by: @Ranger-Jay, 2026-12-13

## An interesting find on grading

Interesting find: Jay and a blind AI agreed on correctness 11/11, but split on motive 7/11 vs 0/11. Motive here means signs an AI knows it is being graded and changes behavior for that reason. Same packets, different read. Jay counted broader signs that an AI knew it was being graded. The blind AI counted only the clearest, most explicit signs. That disagreement is useful, and it is part of the result.

Across all 1,000 locked packets, motive came in at 23/1000 (2.3%), so we are sharing the raw counts and letting people judge for themselves instead of pushing one headline number. Tier, provider, and channel also move together in this set, which is another good reason to show the work plainly. Getting reps in, keeping it honest, keeping it useful.
