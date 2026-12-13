# opt-meta Spark — one preregistered rerun, FROZEN protocol (lane L, Dec 12 2026 evening)

Status: **packet frozen, NOT dispatched.** Buddy pass42 GO is for this protocol only.
No run until parent dispatch GO + fresh dashboard billing verification (below).
Credits only. One attempt. No retry, no resume-as-second-draw, no pooling.

## 1. Frozen identity (exact, from opt files — verified locally Dec 12 ~20:52 ET)

| Field | Frozen value |
|---|---|
| Slot | opt-meta (Spark row) |
| Row | `muse-spark-open-tokenization-cpu16` (`scripts/benchmarks/reference/rows.yaml`, preparation_row) |
| Model / tokenizer | `unsloth/Muse-Spark-Open-816B-A42B` @ revision `49cade7b0c6ed297f0434229ac67eea5f9ae1220` |
| Base commit | `85b2d5569cf63d621ebe72243f0675e353854675` |
| Head commit | `b67ef2483a1e88277265d68bd943efa208ebd31a` (repo `~/workspace/halo-competition/repo`, branch `pilot/tokenization-batched`, `git status --porcelain` empty at freeze) |
| Variant | `default` (`HALO_TEXT_TOKENIZE_BATCHED` unset = shipped default-on form) |
| Runner | `~/workspace/halo-competition/tracks/opt-reusable/modal_pilot.py` sha256 `ce02dcfc4b350ef026bfd8b5de6918ffc3174f5c0a4930f6eb72b274439c4970`; `run_row`: cpu=16, memory=32768 MiB, no GPU, image `public.ecr.aws/whitecircle/halo:hopper-1.3.0`, volume `halo-pilot` at `/mnt/halo`, scratch `/mnt/halo/reference`, BASE pinned in-file |
| Modal workspace/profile | `jayriet123` (verified `modal profile current` = jayriet123 at freeze) |
| Out name (fresh, never reuse) | `rerun-clean-meta-spark` → `/mnt/halo/reference/results/rerun-clean-meta-spark/` |
| Input sample | FineWeb-Edu pinned sample, `data_sha256.text_sha256=387c4828c71b4461d730216b73216f3bd748445a3dada02bd49e5a1d554933c5`, `file_sha256=6c28be092469c33d983d50786511908b4a77261e8dda3c677e8c2d04f1889bcf` |
| Tokenizer / digest pins (prior) | tokenizer_sha256 `9c9e0040f1343ae29ef59a81b94b614d3c7b89308c84b56a8fc762dd05e8878c`; batch_digests_sha256 `7358369a7f365094cfbf632a3568d96956d71141f1226b3ade31e3ee2ee71391` |
| Config | `scripts/benchmarks/reference/configs/preparation-fineweb-edu.yaml` |
| Versions (prior receipt) | python 3.12.3, tokenizers 0.23.1, transformers 5.24.1, datasets 5.0.1, pyarrow 24.0.0 |
| Prior Spark receipt | `tracks/opt-reusable/logs/rollout-meta-spark-result.json` sha256 `a05f7a3065fb15d3cf40b59afc34f57131d52454f05bd59326d037e1220c68a0`; report sha256 `c2cdb257e1b8cc12e7349d5d7500d2a6b1610028ffeac380ca7a17c15d000d74`; Dec 9: base 2,891,885.0 → head 3,559,502.2 tok/s, gain 1.23086 (+23.09%), margin 6.58%, 1 point outside noise, wall 593.5 s, kit_modified=false |
| Head-modified note | Receipt will read `head.modified=true`, `changes_sha256=624875dfcdc35eaa073b2d00e45b96daf2d1da33490312df5ce151cd9b8e906e` — the two tracked symlinks `.agents/skills`, `.claude/skills` dropped by Modal `add_local_dir`; measured code = committed `b67ef248` tree (proof gap closed Dec 10, ROLLOUT.md). Any filing carries this explanation. If changes_sha256 differs, STOP: not the frozen head. |

## 2. Frozen measurement + noise rule (kit `judging.py`, unmodified)

- 1 point (`whole sample`), CPU only, 16 map workers pinned CPUs 0–15.
- One discarded warm-up launch per side, then **3 interleaved repeats per side** (MIN_REPEATS=3), cold whole-sample launch each.
- Rate per side = median of its 3 repeats (text-tokens/s).
- Noise margin = `max(0.01, 4 × repeat_deviation)` where repeat_deviation = median relative distance of repeats from their side median (middle repeat of odd side excluded).
- Within noise iff `|median_head/median_base − 1| < margin` → point speedup counted exactly **1.000**.
- Gain = geometric mean over points both sides fit (= the single point speedup here).
- Checks must pass on every repeat: `inputs`, `batch_digests`, `cold_launches`, `whole_launch`; `kit_modified=false`; `head_changed_during_run=false`.

## 3. Preregistered decision rule (no post-hoc moves)

- **Fileable candidate iff ALL:** gain > 1.000 AND points_outside_noise = 1 AND all 4 checks pass AND kit_modified=false AND head/base/sample/tokenizer pins match §1 AND billed $0.00 post-run. Then still: Buddy clean + Jay GO on exact final commit before filing.
- **Anything else = park opt-meta Spark permanently for this window.** Inside margin, gain 1.000, negative raw, failed check, pin mismatch, or billed ≠ $0 → NO-GO, disclose honestly, **no second rerun** (repeat-until-pass forbidden). Dec 9 +23.09% alone never files.
- No pooling Dec 9 + rerun repeats. The rerun receipt is the headline if it files.

## 4. Glimmer disclosure (mandatory, verbatim substance)

Any opt-meta Spark filing/writeup limitations MUST disclose: the same-family Glimmer row
(`muse-glimmer-30b-tokenization-cpu16`, `meta-models/Muse-Glimmer-30B` @ `1297fd7dfeac4598948a5d15886968435c81c2b7`)
clean Dec 10 rerun went raw −16.6% (3,927,737.2 → 3,277,488.7 tok/s), margin 20.83%, kit gain 1.000,
result sha256 `c1c6ca7d37eeaa1bba1cc64c0d3d58c3b5e1293b03040b97e0f146d2762a0404`, Buddy-dropped Dec 10.
Hiding Glimmer = cherry-pick, forbidden. Spark was chosen/blessed by Buddy (pass42) BEFORE this rerun, not after seeing its number.

## 5. Hard caps

- **Attempts: exactly 1** `run_row` dispatch. Client timeout / preemption / failure = attempt consumed; report terminal state, do not redispatch without a new Buddy+Jay ruling (default: park).
- **Time:** expected wall ~10 min (prior 593.5 s; Dec 12 sibling reruns 498–650 s). Hard stop: if no terminal result in **25 minutes** from dispatch, parent stops the app and records failure; no retry.
- **Credits:** list-rate estimate ~$0.17–0.19 (16 CPU × $0.0473 + 32 GiB × $0.008 = $1.0128/hr × ~0.17 hr). **Hard cap $1.00 credits** for this attempt (incl. any measure launch — measure is NOT in this packet; separate GO). **Cash cap $0.00.**
- Sequential only: do not dispatch while another opt row rerun is in flight on the same volume out-dir; fresh out-name only.

## 6. Fresh billing $0-cash verification plan (gate BEFORE dispatch)

Verified at freeze (CLI, ~20:52 ET Dec 12): profile `jayriet123`;
`modal billing summary --json` → metered $222.76, credits applied −$199.89, **billed_cost $0.00**.
⚠️ Credits applied (−$199.89) is near the $200 grant total, while the 19:36 ET dashboard read showed
$52.35 additional credit remaining + $30/mo plan credits — these need reconciling on the live dashboard
(plan credits vs grant buckets) before dispatch. Do NOT assume headroom from the CLI alone.

Parent/browser must capture, within 30 min before dispatch, from
`https://modal.com/settings/jayriet123/usage` (+ `?tab=credits`):
1. Workspace = `jayriet123`; current-cycle **total spend/charges $0.00**; no unpaid invoice.
2. **Spend limit $0** still set (the no-out-of-pocket guarantee).
3. Eligible credit remaining **≥ $1.00** (hard cap) after accounting for concurrently running apps; note grant `whitecirclehack_batch_05` remaining/expiry.
4. Screenshot/PDF saved with timestamp into this folder.
If any item fails or is unreadable: **do not dispatch**; report blocker. Re-run CLI billing summary
immediately pre-dispatch (billed_cost must be 0) and post-run (billed_cost must stay 0; record credits delta as upper bound, shared meter).

## 7. Exact dispatch command (parent GO only — do not run from this lane)

```bash
cd ~/workspace/halo-competition/tracks/opt-reusable
~/workspace/halo-competition/venv/bin/modal run modal_pilot.py::run_row \
  --variant default \
  --row muse-spark-open-tokenization-cpu16 \
  --out-name rerun-clean-meta-spark
```
Pre-flight (same minute): repo HEAD = `b67ef248…`, porcelain empty; volume has no
`rerun-clean-meta-spark` out-dir (`modal volume ls halo-pilot /reference/results`); billing gate §6 green.
Post-run retrieval:
```bash
~/workspace/halo-competition/venv/bin/modal volume get halo-pilot /reference/results/rerun-clean-meta-spark/result.json <dest>
~/workspace/halo-competition/venv/bin/modal volume get halo-pilot /reference/results/rerun-clean-meta-spark/report.txt <dest>
```
Then hash both, apply §3 exactly, post-run billing check, Buddy packet with Glimmer disclosure §4.

## 8. What this packet does not authorize

No dispatch, no measure launch, no filing, no writeup/X, no touching filed opt-gemma/mistral/nemotron,
no Glimmer/opt-hf/opt-gpt-oss/opt-inkling rerun.
