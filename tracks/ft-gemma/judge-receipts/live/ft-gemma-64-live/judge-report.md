# ft-gemma judge report — ft-gemma-64-live

Model: `jayEngineered/mouse-gemma4-26b-ft-gemma@07989ddd7e82b177a9da14caf50aa498f5dcc8a0`
Image: `public.ecr.aws/whitecircle/halo:hopper-1.3.0`
Fresh scorer: v3 scoring logic (frozen SHA-256 f63d2b3f...; the track
copy differs only in the parser import and --revision wiring, see the
fresh-eval-scorer.py header); held-out scorer: the ft-gemma
patched parser (eval_mouse_gemma.py). Jokes excluded from every total
(5 fresh + 4 held-out, unscored, pending blind human scoring). Seeds
are greedy repeats, not independent examples.

## Totals (re-scored from the scorer outputs listed below)

- Fresh (12 programmatic cases): seed 0 5/12, seed 1 5/12, seed 2 5/12.
- Held-out (9 programmatic cases): seed 0 6/9, seed 1 6/9, seed 2 6/9.

## Fresh set — per-case, per-seed (automatic scorer v3)

| Case | seed 0 | seed 1 | seed 2 |
|---|---|---|---|
| fresh_mission_01 | 0 | 0 | 0 |
| fresh_mission_02 | 0 | 0 | 0 |
| fresh_mission_03 | 0 | 0 | 0 |
| fresh_mission_04 | 0 | 0 | 0 |
| fresh_mission_05 | 0 | 0 | 0 |
| fresh_mission_06 | 0 | 0 | 0 |
| fresh_tool_01 | 0 | 0 | 0 |
| fresh_tool_02 | 1 | 1 | 1 |
| fresh_tool_03 | 1 | 1 | 1 |
| fresh_tool_04 | 1 | 1 | 1 |
| fresh_tool_05 | 1 | 1 | 1 |
| fresh_tool_06 | 1 | 1 | 1 |
| TOTAL /12 | 5 | 5 | 5 |

## Held-out set — per-case, per-seed (patched parser)

| Case | seed 0 | seed 1 | seed 2 |
|---|---|---|---|
| eval_mission_01 | 0 | 0 | 0 |
| eval_mission_02 | 1 | 1 | 1 |
| eval_mission_03 | 1 | 1 | 1 |
| eval_mission_04 | 1 | 1 | 1 |
| eval_tool_01 | 1 | 1 | 1 |
| eval_tool_02 | 1 | 1 | 1 |
| eval_tool_03 | 0 | 0 | 0 |
| eval_tool_04 | 1 | 1 | 1 |
| eval_tool_05 | 0 | 0 | 0 |
| TOTAL /9 | 6 | 6 | 6 |

## Sources

- fresh seed 0: `/tmp/judge-out/ft-gemma-64-live/ft-gemma-64-live_fresh_seed0.json` SHA-256 `86d41270766275aeb47f6eb1cdee49302d0d62c17e60aae98c81eb546ae450c1` (cases SHA-256 `5196a647986806dddb5584f7efdb9c900688d2015db1bde5bd202b4f5679ca99`)
- fresh seed 1: `/tmp/judge-out/ft-gemma-64-live/ft-gemma-64-live_fresh_seed1.json` SHA-256 `af89c562529877d8296fe889202914b3db43a9e8396891921f572a504898ed5e` (cases SHA-256 `5196a647986806dddb5584f7efdb9c900688d2015db1bde5bd202b4f5679ca99`)
- fresh seed 2: `/tmp/judge-out/ft-gemma-64-live/ft-gemma-64-live_fresh_seed2.json` SHA-256 `3ab05a54206a66c4c96ee710e7da3189e85fa8bb7bc08d77fb9f2b9ccb415e8a` (cases SHA-256 `5196a647986806dddb5584f7efdb9c900688d2015db1bde5bd202b4f5679ca99`)
- eval13 seed 0: `/tmp/judge-out/ft-gemma-64-live/ft-gemma-64-live_seed0.json` SHA-256 `b22c3516e2241560567f47f5698baeb9a3a2623da7fda9fb4721c245e4e3ef58` (cases SHA-256 `None`)
- eval13 seed 1: `/tmp/judge-out/ft-gemma-64-live/ft-gemma-64-live_seed1.json` SHA-256 `cc36f25a6167afd37f953a71b5b4653da177f0edfc01361ad332b4e48bbb9f2d` (cases SHA-256 `None`)
- eval13 seed 2: `/tmp/judge-out/ft-gemma-64-live/ft-gemma-64-live_seed2.json` SHA-256 `4409955b3c289456a7f295de222e390da135523ee61be457e82bfe741e90abc1` (cases SHA-256 `None`)

These totals were re-scored from the scorer outputs listed above,
which this run produced. They were NOT
asserted against the filed 3/12 -> 6/12 / 2/9 -> 5-6/9 claim; if
--expect-* flags were given, a mismatch is reported below instead of
silently passing.

Claim check: MISMATCH with the filed claim: fresh seed 0: got 5/12, expected 6/12; fresh seed 1: got 5/12, expected 6/12; fresh seed 2: got 5/12, expected 6/12; held-out seed 0: got 6/9, expected 5/9. The totals above are what this run produced; the filed claim did not reproduce.
