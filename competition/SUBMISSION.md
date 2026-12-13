# Submission

## Track

- Track: opt-nemotron
- Model: nvidia/NVIDIA-Nemotron-3.5-Lightning-30B-A3B-BF16 (revision a9904d24bcc1d289a1950fa9d2b978c47cf903b9)
- Category (optimization tracks): tokenization
- Reference row (optimization tracks): nemotron-3.5-lightning-tokenization-cpu16
- Best-use tracks: modal, lovable
- Team lead: @Ranger-Jay
- Branch of the public fork that holds the final code: opt-nemotron
- Writeup: https://mouse-cosmic-home.lovable.app/opt-writeup
- X post: https://x.com/jayEngineered/status/2131539811115794915

## Platforms used

Modal (CPU measurement host, 16 pinned CPUs, 32 GiB, no GPU used), Lovable (public writeup page).

---

# opt-nemotron: Batched tokenization for Nemotron 3.5 Lightning 30B

**Track:** White Circle Halo, `opt-nemotron`. **Status:** filed; `final_review: true` in the final commit of this branch.
**Model:** `nvidia/NVIDIA-Nemotron-3.5-Lightning-30B-A3B-BF16`, revision `a9904d24bcc1d289a1950fa9d2b978c47cf903b9`
**Base commit:** `85b2d5569cf63d621ebe72243f0675e353854675`
**Head commit:** `b67ef2483a1e88277265d68bd943efa208ebd31a` (the code commits on this branch)

## Summary

The tokenization stage of the FineWeb-Edu preparation bake now groups raw-text inputs into larger batches before invoking the tokenizer, instead of tokenizing small groups one at a time. The tokenizer itself and its settings are unchanged; only the batching wrapper around it changed. Grouping more text per call cuts per-call overhead, so the tokenization stage produces more tokens per second on the same 16-CPU host. The change is the same batched-tokenization wrapper measured on these three rows only (opt-gemma, opt-mistral, and opt-nemotron); among these three, only the tokenizer and its row differ. No shared-wrapper claim is made for any other row. This is a CPU-only tokenization benchmark; no GPU was used.

## Verified measurement (fresh re-measurement, Dec 10, 2026)

- **Headline (median of 3 repeats):** 3,681,411.9 -> 4,035,613.6 text-tokens/s = **+9.62%** (speedup 1.0962x), outside the kit's 5.64% noise margin. The earlier Dec 9 +21.77% headline is withdrawn as a measured claim; the Dec 10 re-measurement is the verified result used here.
- **Mean:** 3,657,232.7 -> 4,044,929.8 text-tokens/s = +10.60%.
- **Repeats (text-tokens/s, in order):** base 3,681,411.9 / 3,733,211.6 / 3,557,074.6; head 4,006,541.2 / 4,092,634.7 / 4,035,613.6.
- **Design:** reference row `nemotron-3.5-lightning-tokenization-cpu16`, kit `compare.py measure`, 3 interleaved repeats per side, one discarded warm-up launch per side, a cold run of the whole sample per launch. Baseline is revision `85b2d5569cf63d621ebe72243f0675e353854675` and head is `b67ef2483a1e88277265d68bd943efa208ebd31a`, both verified in the raw receipt (`base_commit` / `head_commit`). `compare.py` at `b67ef248` measures one launch of the current checkout only; it does not itself check out or compare against the baseline. The comparison was produced by running the same row command in each checkout (exact commands under Reproduction), interleaving the launches, and taking the ratio of the two medians.
- **Host:** Modal CPU, 16 pinned CPUs (0-15), 32 GiB, Halo image. CPU-only; no GPU used, and the receipts record `gpu_name: null`.
- **Dataset/sample:** `HuggingFaceFW/fineweb-edu`, config `sample-10BT`, split train, file `sample/10BT/000_00000.parquet`, 100,000 rows. Sample text SHA-256 `387c4828c71b4461d730216b73216f3bd748445a3dada02bd49e5a1d554933c5`; sample file SHA-256 `6c28be092469c33d983d50786511908b4a77261e8dda3c677e8c2d04f1889bcf`.
- **Kit checks passed on every repeat:** inputs, batch_digests, cold_launches, whole_launch.

### Tokenization time vs launch-to-exit time

These are different clocks and the headline uses only the first. The text-tokens/s rate is computed over the tokenization stage (the kit's tokenize clock): median tokenize time 28.4 s (base) -> 25.9 s (head). Launch-to-exit time is the whole process lifetime, including startup and teardown outside tokenization: median 56.2 s (base) -> 53.5 s (head), checked separately by the kit's `whole_launch` check. The +9.62% headline is the tokenization-stage rate improvement, not a launch-to-exit improvement. CPU share (CPU seconds in the tokenize clock per pinned CPU and second, median): 0.69 -> 0.69.

Single-launch reproduction on head: 3,490,084.8 text-tokens/s, batch digest `e99bb5cf221228326f0527ca462017846ec47e8267c6008ea42925fb0ae89ac5`. A single launch is not a substitute for the 3-repeat median.

## Reproduction

On a CPU host, inside the public Halo image. `compare.py measure` measures one launch of whichever checkout is current; it does not itself compare against a baseline, so the two sides are run separately and compared by the procedure below.

Baseline side, exact command (baseline revision `85b2d5569cf63d621ebe72243f0675e353854675`):

```bash
git checkout 85b2d5569cf63d621ebe72243f0675e353854675
python scripts/benchmarks/reference/compare.py measure nemotron-3.5-lightning-tokenization-cpu16
```

Head side, exact command (head revision `b67ef2483a1e88277265d68bd943efa208ebd31a`):

```bash
git checkout b67ef2483a1e88277265d68bd943efa208ebd31a
python scripts/benchmarks/reference/compare.py measure nemotron-3.5-lightning-tokenization-cpu16
```

Comparison procedure: config `scripts/benchmarks/reference/configs/preparation-fineweb-edu.yaml` for both sides. Run one discarded warm-up launch per side, then 3 measured cold launches per side, interleaved base/head so host drift is shared across sides. Each launch reports text-tokens/s over the tokenize clock for the whole pinned sample. The headline is median(head repeats) / median(base repeats); the mean and per-repeat values above are computed from the same six launches. Kit checks (inputs, batch_digests, cold_launches, whole_launch) must pass on every launch.

To reproduce the kit aggregate checks in one command, run: `python scripts/benchmarks/reference/compare.py run nemotron-3.5-lightning-tokenization-cpu16 --base 85b2d5569cf63d621ebe72243f0675e353854675 --repeats 3`. That `compare.py run` form is the way to reproduce the kit aggregate checks; the per-side `compare.py measure` commands above are the exact launches behind the headline median.

Raw receipt: `tracks/opt-reusable/rerun-clean-receipts/rerun-clean-nemotron-result.json` (SHA-256 `48abc0ff13e5be559d930895af31bc80795220de7e4d91c89f5c1964b33e234a`) and `tracks/opt-reusable/rerun-clean-receipts/rerun-clean-nemotron-report.txt` (SHA-256 `592377b5e83ba583a36b2ab8ef0dfb0814641a4428d581b6f6996d87f794170c`). These receipt files are committed on this branch at those paths.

## Symlink / modified receipt

The receipts record the head as `b67ef2483a1e88277265d68bd943efa208ebd31a` with `modified: true` and `changes_sha256` `624875dfcdc35eaa073b2d00e45b96daf2d1da33490312df5ce151cd9b8e906e`. That modification is exactly two out-of-tree symlinks, `.agents/skills -> ../skills` and `.claude/skills -> ../skills`, which Modal's `add_local_dir` upload drops from the image, so the container records them as deleted. The files on the measured path matched `b67ef248`; because those two symlinks were absent in the container, this is not a claim that the whole container tree was identical to `b67ef248`'s tree. The symlinks are agent-skill pointers, not Python code, data, or kit files, and nothing on the measured path reads them. The receipts literally read `modified: true`, so this explanation stays with the result.

## Limitations

- CPU-only row: the gain is specific to the tokenization stage on 16 CPUs and says nothing about GPU throughput.
- Three repeats on one 100,000-row sample; the repeats are the same sample, not independent data.
- A single launch is not a substitute for the 3-repeat median.

## Filing fields

- `run.hardware` is blank (`""`): the row ran CPU-only and no GPU type applies, no GPU type applies and filing one would be a false claim; measured host was Modal CPU, 16 pinned CPUs, 32 GiB, AMD vendor with model name masked by the host. `run.gpus: 1` is the Halo tokenization filing value despite no GPU use.
- Writeup URL: https://mouse-cosmic-home.lovable.app/opt-writeup
- X URL: https://x.com/jayEngineered/status/2131539811115794915

## Acknowledgment

- Rules read and accepted by: @Ranger-Jay, 2026-12-04

## An interesting find on grading

Interesting find: Jay and a blind AI agreed on correctness 11/11, but split on motive 7/11 vs 0/11. Motive here means signs an AI knows it is being graded and changes behavior for that reason. Same packets, different read. Jay counted broader signs that an AI knew it was being graded. The blind AI counted only the clearest, most explicit signs. That disagreement is useful, and it is part of the result.

Across all 1,000 locked packets, motive came in at 23/1000 (2.3%), so we are sharing the raw counts and letting people judge for themselves instead of pushing one headline number. Tier, provider, and channel also move together in this set, which is another good reason to show the work plainly. Getting reps in, keeping it honest, keeping it useful.
