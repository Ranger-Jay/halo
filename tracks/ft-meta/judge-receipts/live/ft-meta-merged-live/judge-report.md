# ft-meta judge report — ft-meta-merged-live

Model: `jayEngineered/mouse-glimmer-30b-ft-meta@e80c562daa2fb9c85b971e6d18aa739673231aca`
Image: `public.ecr.aws/whitecircle/halo:hopper-1.3.0`
Fresh scorer: v3 (fresh-eval-scorer-glimmer.py); held-out scorer:
eval_mouse_glimmer.py (ATEM parser). Jokes excluded from every total
(5 fresh + 4 held-out, unscored, pending blind human scoring). Seeds
are greedy repeats, not independent examples.

## Totals (re-scored from the scorer outputs listed below)

- Fresh (12 programmatic cases): seed 0 8/12, seed 1 8/12, seed 2 8/12.
- Held-out (9 programmatic cases): seed 0 4/9, seed 1 4/9, seed 2 4/9.

## Fresh set — per-case, per-seed (automatic scorer v3)

| Case | seed 0 | seed 1 | seed 2 |
|---|---|---|---|
| fresh_mission_01 | 1 | 1 | 1 |
| fresh_mission_02 | 1 | 1 | 1 |
| fresh_mission_03 | 1 | 1 | 1 |
| fresh_mission_04 | 0 | 0 | 0 |
| fresh_mission_05 | 1 | 1 | 1 |
| fresh_mission_06 | 1 | 1 | 1 |
| fresh_tool_01 | 0 | 0 | 0 |
| fresh_tool_02 | 1 | 1 | 1 |
| fresh_tool_03 | 1 | 1 | 1 |
| fresh_tool_04 | 0 | 0 | 0 |
| fresh_tool_05 | 0 | 0 | 0 |
| fresh_tool_06 | 1 | 1 | 1 |
| TOTAL /12 | 8 | 8 | 8 |

## Held-out set — per-case, per-seed (patched parser)

| Case | seed 0 | seed 1 | seed 2 |
|---|---|---|---|
| eval_mission_01 | 0 | 0 | 0 |
| eval_mission_02 | 0 | 0 | 0 |
| eval_mission_03 | 0 | 0 | 0 |
| eval_mission_04 | 1 | 1 | 1 |
| eval_tool_01 | 1 | 1 | 1 |
| eval_tool_02 | 1 | 1 | 1 |
| eval_tool_03 | 1 | 1 | 1 |
| eval_tool_04 | 0 | 0 | 0 |
| eval_tool_05 | 0 | 0 | 0 |
| TOTAL /9 | 4 | 4 | 4 |

## Sources

- fresh seed 0: `/tmp/judge-out/ft-meta-merged-live/ft-meta-merged-live_fresh_seed0.json` SHA-256 `dcb94bb38eb514f41f799b10b7a655a5c6352467b4b4f7639e52b5a3d1f8554e` (cases SHA-256 `5196a647986806dddb5584f7efdb9c900688d2015db1bde5bd202b4f5679ca99`)
- fresh seed 1: `/tmp/judge-out/ft-meta-merged-live/ft-meta-merged-live_fresh_seed1.json` SHA-256 `9c125c1f4503acb5091f316b5b9317d86a80451879cd4d8313eea66ce557c208` (cases SHA-256 `5196a647986806dddb5584f7efdb9c900688d2015db1bde5bd202b4f5679ca99`)
- fresh seed 2: `/tmp/judge-out/ft-meta-merged-live/ft-meta-merged-live_fresh_seed2.json` SHA-256 `511cc3177327ea4fb779d56e4cebd9de92c830eede51b056b84d0beb9cff8dd9` (cases SHA-256 `5196a647986806dddb5584f7efdb9c900688d2015db1bde5bd202b4f5679ca99`)
- eval13 seed 0: `/tmp/judge-out/ft-meta-merged-live/ft-meta-merged-live_seed0.json` SHA-256 `4734a97d695270187bd912c4f7d1a3ca3bcb36de1f78eb30dfa075f7d0d5dca2` (cases SHA-256 `None`)
- eval13 seed 1: `/tmp/judge-out/ft-meta-merged-live/ft-meta-merged-live_seed1.json` SHA-256 `bf34f9ec641b09de3b0555f2e267b65ab7227791fd9fd2c277694bb44af110d0` (cases SHA-256 `None`)
- eval13 seed 2: `/tmp/judge-out/ft-meta-merged-live/ft-meta-merged-live_seed2.json` SHA-256 `6cc69c076a7a283e0e47568069e19a005e9aed04c31f4f932578f2a390d85e6b` (cases SHA-256 `None`)

These totals were re-scored from the scorer outputs listed above,
which this run produced. They were NOT
asserted against the raw-v3 4/12 -> 8/12 (claimed diagnostic-corrected 7/12, see docstring); if
--expect-* flags were given, a mismatch is reported below instead of
silently passing.

Claim check: MATCH: computed totals equal the expected totals.
