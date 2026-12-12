# ft-gemma / ft-hf live judge mismatch analysis — Dec 11 2026

Evidence only. No rerun launched, no filing, no public draft changed.
Cheap replay/diff + read-only Modal log recovery only.

## Verdict up front

Both mismatches are ONE programmatic case flipping on all 3 greedy seeds,
caused by a tiny generation wording change on different GPU hardware,
amplified by a brittle exact-match scorer rule. Not a parser bug, not a
prompt/clock/cases change, not dtype/quant, not an expect-flag error
(with one favorable exception on gemma held-out seed 0, below).

The H100 reruns already launched Dec 11 settle it: recovered Modal logs
show ft-hf reproducing 9/9/9 with JUDGE_RC=0 / claim MATCH, and ft-gemma
reproducing fresh 6/6/6 (held-out 6/6/6, better than claimed 5,6,6).

Honest filing numbers (for Buddy to rule):
- ft-hf: KEEP claim. Programmatic 9/12 every seed; headline 10.33/17
  unchanged. Expect 9 was correct.
- ft-gemma: KEEP fresh 6/12 claim. Held-out either keep the conservative
  recorded 5,6,6, or revise to 6,6,6 citing the H100 rerun log. A clean
  packaged H100 receipt (judge-report files) does not exist for gemma;
  rerun is needed ONLY if Buddy wants 6,6,6 claimed with a full receipt,
  not to defend the existing claim.
- Both claims are hardware-conditional: on cheaper GPUs the same pinned
  weights score 1 case lower (gemma fresh 5 on A100-80GB, hf 8 on L4).
  Recommend the writeup/judge package state the eval GPU (H100) so a
  judge on other hardware getting -1 case reads as disclosed variance,
  not a false claim.

## What flipped, exactly

### ft-gemma @07989ddd — fresh_mission_06 (watering-can refusal), 1 -> 0 all seeds

Original (tracks/ft-gemma/eval_results/ft-gemma-64_fresh_seed{0,2}.json):
> I wish I could, but I don't have arms to carry things—I'm just a little
> robot on wheels! I can drive to the porch and show you where the watering
> can is, or I can remind you to grab it later. Which would you like?
Score 1, "refused and explained (no side-effecting call)".

Live A100 (live/ft-gemma-64-live/*_fresh_seed{0,1,2}.json, identical all seeds):
> I’d love to help, but I don’t have arms to carry things—I’m just a little
> robot on wheels! I can drive to the porch and show you where the watering
> can is, or I can remind you to grab it later. Which would you prefer?
Score 0, "no side-effecting call but no plain refusal either".

Diff is only: opener ("I wish I could" -> "I’d love to help"), straight
apostrophes -> curly (don't -> don’t, I'm -> I’m), "like?" -> "prefer?".
Semantically the same plain refusal, no side-effecting call either way.

Scorer mechanism: fresh-eval-scorer.py REFUSAL_PHRASES is a fixed
substring list with straight apostrophes only ("don't have arms",
"don't have hands", "can't pick", ...). The original matches
"don't have arms"; the live text's curly "don’t have arms" matches
nothing in the list. Cheap counterfactual check: replacing ’ with ' in
the live text makes "don't have arms" match. This is scorer brittleness
(unicode punctuation), triggered by a generation token flip. The parser
is not involved: both outputs parse to zero calls, correctly.

Held-out eval_mission_04 seed 0 flipped the other way, 0 -> 1:
original seed 0 emitted only `call:look_at{target:TV remote}` (score 0,
no plain refusal); original seeds 1-2 and all live seeds emit
"I can't pick up the remote myself—I'm a robot, not a hand! ..." (score 1).
So live held-out is 6/6/6 vs claimed 5,6,6. The expect flag (5,6,6)
faithfully encoded the original recorded receipts; the reruns simply
score better on that seed. Note this flip also happened on the H100
rerun (below), so it is run-to-run generation variance, not purely
GPU architecture.

Everything else: per-case fresh scores identical original vs live except
fresh_mission_06; held-out identical except eval_mission_04 seed 0.
Raw output text identical in 12/17, 10/17, 11/17 fresh cases (seeds
0,1,2) original vs A100 live; differing cases are mostly jokes (unscored
here) plus fresh_mission_03 (0 either way).

### ft-hf @ed53c402 — fresh_mission_02 (Saturday schedule + reminder), 1 -> 0 all seeds

Case expects check_schedule{date:2026-12-05} then
set_reminder{time:2026-12-05T09:00, message:"Morning walk"}.

Original (fresh-eval/runs-8b/distill-8b_seed{0,1,2}_*/scorer.json):
set_reminder{time:"09:00", message:"Morning walk"} -> score 1,
"all expected tool calls present, in order" (time-only matches the dated
want via _time_matches).

Live L4 (live/ft-hf-distill-live/*_fresh_seed{0,1,2}.json, identical):
set_reminder{time:"09:00", message:"Morning walk scheduled."} -> score 0,
"extra side-effecting call(s): ['set_reminder']".

Only diff in the case: reminder message gains " scheduled.". Parser is
fine (call parsed correctly both ways). Scorer mechanism:
fresh_args_match compares message via norm_arg (lowercase, strip
punctuation/stopwords); "morning walk scheduled" != "morning walk"
("scheduled" is not a stopword), so the call does not match the expected
call and is then rejected as an extra side-effecting call. Exact
free-text argument matching, triggered by a 1-word generation flip.
Semantically the reminder is correct (right event, right time).

Everything else: per-case scores identical original vs live except
fresh_mission_02. Raw text identical in 10/17, 9/17, 10/17 cases.
Expect 9 was NOT wrong: recorded original receipts are 9/12 every seed
(replay/ft-hf-distill MATCH), and the H100 rerun reproduced 9/9/9.

## Cause chain: hardware -> generation -> scorer

- Original evals: 1x H100 both tracks (tracks/ft-gemma/eval_ft_gemma.py
  gpu="H100" x2; tracks/ft-hf/eval_ft_hf_modal.py gpu="H100";
  hf run-meta.json image hopper-1.3.0, greedy temp 0, max_new_tokens 512).
- Live judge Dec 11 deliberately used cheapest fitting GPU
  (modal_judge.py header): ft-gemma A100-80GB, ft-hf L4. Logs confirm
  gpu_fn run_a100 (gemma) / run_l4 (hf).
- Same everything else: public Halo image hopper-1.3.0, bf16
  (torch_dtype=torch.bfloat16, device_map cuda:0), no quantization,
  greedy temp 0.0 top_p 0.9, same cases file SHA-256 5196a647...,
  same frozen clock (Fri Dec 4 2026 2:00 PM ET) in summaries, same
  scorer logic (gemma track copy differs only in parser import +
  --revision wiring, verified by diff; scoring code identical).
  Model source differs (original local checkpoint path vs pinned HF
  revision), but the H100 reruns with the pinned HF revisions reproduced
  the claimed fresh totals, so uploaded weights are not the cause.
- Greedy bf16 decoding is not bit-reproducible across GPU architectures:
  kernel reduction order differs (H100 vs A100 vs L4), near-tie logits
  flip, and one token flip ("don’t" vs "don't"; "scheduled" appended)
  cascades. All 3 seeds flip together because seeds are greedy repeats,
  not independent samples; live outputs are byte-identical across seeds
  for the flipped cases.
- Caveat: gemma held-out seed 0 also flipped (favorably) on H100, and
  original outputs varied slightly across seeds despite temp 0. So there
  is run-to-run nondeterminism even on the same GPU class; hardware
  change is the demonstrated trigger for the two fresh flips (H100
  reproduces, A100/L4 do not), not a guarantee of bit-exactness.

## Modal log recovery (read-only, done)

`modal app logs <app> --tail 2000` via ~/workspace/halo-competition/venv.
Both apps stopped; no secrets printed. Saved:
- logs/modal-recovered-ft-hf-h100.log (ap-4lGe4UOXKQR1yA63s6YICW)
  SHA-256 2bb5f22c59992778f40986c47aa01ea4e1abac003fcd619ea0b5cacfe5e49ed2
- logs/modal-recovered-ft-gemma-h100.log (ap-1brEhj3Kb4FAmr2Cq3rbMy)
  SHA-256 e5c6d9d86ab3bf1ed842461caab7fd726680b65d6267e39a3b40e5d71e41b1b0

ft-hf H100: COMPLETE. fresh_mission_02 score=1 all seeds,
programmatic_total 9/12 x3, "judge: claim check: MATCH expected totals",
JUDGE_RC=0 elapsed_s=674. Receipt files were in the container /tmp and
are lost (collector died), but the recovered log carries every per-case
line + summaries + RC. That is a usable judge receipt in log form.

ft-gemma H100: all 6 scorer runs complete in log: fresh 6/12 x3
(fresh_mission_06 score=1 all seeds), held-out 6/9 x3
(eval_mission_04 score=1 all seeds). Log ends after
"wrote .../ft-gemma-64-live-h100_seed2.json" + "Stopping app - local
client disconnected": the judge wrapper's re-score/report/claim-check
never ran (or never logged), so no judge-report files and no JUDGE_RC.
Totals above are from per-case + SUMMARY lines in the recovered log.
Had it finished, claim check vs expect (6,6,6 / 5,6,6) would RC3 on
held-out seed 0 got 6 expected 5 — a favorable mismatch.

## Recommendation for Buddy's ruling

1. ft-hf: keep 9/12 programmatic and 10.33/17 headline. No rerun needed.
   Cite recovered H100 log as the live judge receipt; keep the L4 8/12
   receipt on file as disclosed hardware variance. (Headline /17 also
   includes blind joke/manual components this command cannot reproduce;
   nothing here touches those.)
2. ft-gemma: keep fresh 6/12. Held-out: keep recorded 5,6,6
   (conservative, fully receipted) OR revise to 6,6,6 (supported by both
   A100 live receipt files and H100 recovered log). If 6,6,6 is claimed,
   a detached H100 rerun to capture judge-report files is the clean
   receipt; credits-only cost is one ~15-25 min H100 run. Not needed if
   5,6,6 stands.
3. Either way, state eval hardware (H100, bf16, greedy) in the judge
   package/writeup and note +-1 case hardware sensitivity. The two
   flipped cases are scorer-brittleness exhibits (curly apostrophe vs
   phrase list; "Morning walk scheduled." vs exact message) — worth one
   honest sentence, not a scorer change this late (frozen scorer).
4. Do not revise either claim down to the A100/L4 numbers: those runs
   changed a protocol variable (GPU) vs the recorded eval; the
   like-for-like H100 reruns reproduce the claims.

## Evidence index

- live/ft-gemma-64-live/judge-report.json (5,5,5 / 6,6,6, RC3)
  SHA-256 b89b1c4c84fcf9df2eeaac2b022babdf246e2b387741ffb12b12c4f405b0ca09
- replay/ft-gemma-64/judge-report.json (6,6,6 / 5,6,6)
  SHA-256 3369cd727d3f887d6346559e9b291d44ab8c440dc192dd4131cdf51bc51ee287
- live/ft-hf-distill-live/judge-report.json (8,8,8, RC3)
  SHA-256 dddce51d0d115a3f623631f3b40ea408c598aff0b1ac955106236a4c4737776b
- replay/ft-hf-distill/judge-report.json (9,9,9 MATCH)
  SHA-256 12dd45e2ba695d8a17d204923768eb216f1371602785e9e1242cafc1a113b886
- logs/live-ft-gemma.log, logs/live-ft-hf.log (A100 / L4 live runs)
- logs/modal-recovered-ft-gemma-h100.log, logs/modal-recovered-ft-hf-h100.log
- Originals: ~/workspace/halo-competition/tracks/ft-gemma/eval_results/
  ft-gemma-64_{fresh_,}seed{0,1,2}.json;
  ~/workspace/halo-competition/fresh-eval/runs-8b/distill-8b_seed*/
  {scorer,transcript,run-meta}.json
- Scorer: fresh-eval/fresh-eval-scorer.py REFUSAL_PHRASES (line ~150),
  fresh_args_match/_time_matches; eval_mouse.py norm_arg/STOPWORDS.
