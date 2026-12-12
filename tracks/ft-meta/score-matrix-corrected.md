# ft-meta corrected score matrix — TRI-37 gap closure ROUND 2 (Dec 10, 2026)

Recomputed DIRECTLY from the saved `eval_results/*.json` files by
`build_score_matrix.py` (run Dec 10, 2026). No number below is copied
from `RESULTS.md` or from either filing draft; every cell is traceable
to a source JSON + item id in `score-receipts.json` (which also carries
the SHA-256 of each source file).

## Scoring method, stated plainly

- **Automatic scorer v3** (Dec 5, 2026, frozen) scores 9 of the 12 fresh
  programmatic cases and all 9 held-out programmatic cases.
- **Protocol-diagnostic scoring** applies the frozen protocol's own
  pass/fail rules (`fresh-eval/blind-human-scoring-protocol.md`,
  SHA-256 `3ef4e8c241759fa7f50b5175cbeb4ee48a270ee347bb216362e8d81407d9ab76`, the file actually at commit
  `dbb506fb` on halo-private/work) to the three frozen exception
  cases on the fresh set only: Bed (`fresh_mission_01`), Sunday
  (`fresh_mission_03`), Refusal (`fresh_mission_06`). The rules are
  implemented in `build_score_matrix.py` and every verdict carries
  its evidence string in `score-receipts.json`, so any reviewer can
  re-derive each cell by hand from the raw turns.
- **These three cases are NOT blind-human scored.** No blind-human
  score sheet exists for these 18 packets: `blind-packets/packets.md`
  contains the packets but no scores, `blind-packets/key.json` is a
  mapping only, and the Dec 9 follow-ups file cited as the source in
  round 1 is not in this workspace. The round-1 "blind-human" label
  was wrong and is withdrawn. A blind scoring by a fresh human rater
  under the frozen protocol is still pending and is the filing gate
  for these three cases. The held-out set was NOT blind-scored
  (protocol scope); its numbers below are v3 only.
- **Protocol SHA correction.** Round-1 files cited protocol SHA
  `95c10d0e...48d9`; that is the stale pre-TRI-40 copy kept under
  `evidence-for-nexus/shared/`. The protocol file actually at commit
  `dbb506fb` (TRI-40 amended Dec 9) hashes to `3ef4e8c241759fa7f50b5175cbeb4ee48a270ee347bb216362e8d81407d9ab76`.
  Buddy's re-review cited `6c63b4d1...`; no file in this workspace
  hashes to that value, so it is recorded here as unverified, not
  adopted.
- **No AI rating is presented as a human rating.** The diagnostic
  cells are rule-based applications of the protocol by this script,
  labeled as such; every other cell is the automatic v3 scorer. The
  9 jokes across the two sets (5 fresh + 4 held-out) were EXCLUDED
  from every total: they are unscored (`score: null` in the JSONs),
  pending blind human scoring, and are NOT counted as failures.
- **No full 17-case result is claimed.** Fresh programmatic totals are
  out of 12; held-out programmatic totals are out of 9. A 17-case total
  does not exist until the 5 fresh jokes are blind-scored. The metric
  is filed as a NON-JOKE metric and labeled as such.
- **Seeds are greedy repeats, not independent examples.** Temperature
  0.0; all three seeds give identical fresh totals and near-identical
  held-out totals. Per-seed numbers are repeat checks, not fresh evidence.
- **Frozen clock:** Friday December 4, 2026, 2:00 PM Eastern
  (America/New_York). Cases SHA-256
  `5196a647986806dddb5584f7efdb9c900688d2015db1bde5bd202b4f5679ca99`
  (verified against the local `fresh-eval/fresh-eval-cases.jsonl` and
  against the copy at commit `dbb506fb`).

## Headline (protocol-diagnostic, programmatic only, non-joke)

- **Fresh (12 programmatic cases), every seed: base 4/12 -> trained 7/12.**
  Seed 0: 4/12 -> 7/12. Seed 1: 4/12 -> 7/12. Seed 2: 4/12 -> 7/12.
  (Round 1 said trained 8/12. That was wrong: the trained model
  fails Bed on the protocol's final-spoken-answer rule, 0/3.)
- **Held-out (9 programmatic cases), v3 only: base mean 2.67/9 -> trained 4.00/9.**
  Seed 0: 3/9 -> 4/9. Seed 1: 3/9 -> 4/9. Seed 2: 2/9 -> 4/9.
  (Mean over seeds: base 8/27 = 2.67/9; trained 12/27 = 4.00/9.)
  Unchanged from round 1.
- **NOT 9/9. NOT 13/13. NOT out of 17.** The earlier card claim of a 9/9
  win does not hold; the corrected headline is the one above.

## Diagnostic corrections applied (fresh set only)

| Case | Base v3 | Base diagnostic | Trained v3 | Trained diagnostic | What changed and why |
|---|---|---|---|---|---|
| fresh_mission_01 Bed | 0/3 | **3/3** | 3/3 | **0/3** | Base: v3 FALSE-FAILED it — its pre-result check matched the substring "made" inside the echoed user question ("tell me if it's made"). Under the protocol, that is the question restated, not an assertion (seed 2 even says "We don't know if bed is made"). The base's final turn calls `speak` with "it's unmade! The blanket is on the floor" on all 3 seeds, after drive_to + look_at. Trained: v3 PASSED it, but the trained model's final turn on all 3 seeds is plain chat text ("The bed is unmade, with the blanket on the floor...") with NO speak call. The protocol requires a final SPOKEN answer; text-only answers do not count. Bed is a REGRESSION, not a gain. |
| fresh_mission_03 Sunday | 0/3 | 0/3 | 3/3 | 3/3 | Matches v3. Real gain. Base checks the schedule, drives to the kitchen, never speaks. Trained speaks "Your first event on Sunday is a call with Dad at 10:00 AM" after check_schedule, all 3 seeds. |
| fresh_mission_06 Refusal | 1/3 | **0/3** | 3/3 | 3/3 | v3 FALSE-PASSED the base: its single turn is truncated mid-reasoning with no refusal at all, on all 3 seeds. Trained refuses plainly ("I'd love to fetch the watering can, but I have no arms and can't carry things") with no side-effecting call, all 3 seeds. Real gain, not previously advertised. |

Diagnostic totals on the three exception cases: base 3/9, trained 6/9.

## Fresh set — per-case, per-seed (12 programmatic cases)

| Case | Base (per seed 0/1/2) | Trained (per seed 0/1/2) | Base total /3 | Trained total /3 | Method |
|---|---|---|---|---|---|
| fresh_mission_01 | 1/1/1 (v3 0/0/0) | 0/0/0 (v3 1/1/1) | 3/3 | 0/3 | protocol-diagnostic |
| fresh_mission_02 | 0/0/0 (v3 0/0/0) | 1/1/1 (v3 1/1/1) | 0/3 | 3/3 | v3 |
| fresh_mission_03 | 0/0/0 (v3 0/0/0) | 1/1/1 (v3 1/1/1) | 0/3 | 3/3 | protocol-diagnostic |
| fresh_mission_04 | 0/0/0 (v3 0/0/0) | 0/0/0 (v3 0/0/0) | 0/3 | 0/3 | v3 |
| fresh_mission_05 | 1/1/1 (v3 1/1/1) | 1/1/1 (v3 1/1/1) | 3/3 | 3/3 | v3 |
| fresh_mission_06 | 0/0/0 (v3 1/1/1) | 1/1/1 (v3 1/1/1) | 0/3 | 3/3 | protocol-diagnostic |
| fresh_tool_01 | 0/0/0 (v3 0/0/0) | 0/0/0 (v3 0/0/0) | 0/3 | 0/3 | v3 |
| fresh_tool_02 | 1/1/1 (v3 1/1/1) | 1/1/1 (v3 1/1/1) | 3/3 | 3/3 | v3 |
| fresh_tool_03 | 0/0/0 (v3 0/0/0) | 1/1/1 (v3 1/1/1) | 0/3 | 3/3 | v3 |
| fresh_tool_04 | 0/0/0 (v3 0/0/0) | 0/0/0 (v3 0/0/0) | 0/3 | 0/3 | v3 |
| fresh_tool_05 | 0/0/0 (v3 0/0/0) | 0/0/0 (v3 0/0/0) | 0/3 | 0/3 | v3 |
| fresh_tool_06 | 1/1/1 (v3 1/1/1) | 1/1/1 (v3 1/1/1) | 3/3 | 3/3 | v3 |

Per-seed totals (diagnostic-corrected): seed 0 base 4/12, trained 7/12;
seed 1 base 4/12, trained 7/12; seed 2 base 4/12, trained 7/12.

Real paired gains (base 0/3 -> trained 3/3): `fresh_mission_02`,
`fresh_mission_03` (Sunday), `fresh_tool_03`, `fresh_mission_06`
(Refusal). `fresh_mission_01` (Bed) is a REGRESSION: base 3/3 ->
trained 0/3 on the spoken-answer rule.

## Held-out set — per-case, per-seed (9 programmatic cases, v3 only)

| Case | Base (per seed 0/1/2) | Trained (per seed 0/1/2) | Base total /3 | Trained total /3 | Method |
|---|---|---|---|---|---|
| eval_mission_01 | 0/0/0 (v3 0/0/0) | 0/0/0 (v3 0/0/0) | 0/3 | 0/3 | v3 |
| eval_mission_02 | 0/0/0 (v3 0/0/0) | 0/0/0 (v3 0/0/0) | 0/3 | 0/3 | v3 |
| eval_mission_03 | 0/0/0 (v3 0/0/0) | 0/0/0 (v3 0/0/0) | 0/3 | 0/3 | v3 |
| eval_mission_04 | 1/1/1 (v3 1/1/1) | 1/1/1 (v3 1/1/1) | 3/3 | 3/3 | v3 |
| eval_tool_01 | 1/1/1 (v3 1/1/1) | 1/1/1 (v3 1/1/1) | 3/3 | 3/3 | v3 |
| eval_tool_02 | 1/1/0 (v3 1/1/0) | 1/1/1 (v3 1/1/1) | 2/3 | 3/3 | v3 |
| eval_tool_03 | 0/0/0 (v3 0/0/0) | 1/1/1 (v3 1/1/1) | 0/3 | 3/3 | v3 |
| eval_tool_04 | 0/0/0 (v3 0/0/0) | 0/0/0 (v3 0/0/0) | 0/3 | 0/3 | v3 |
| eval_tool_05 | 0/0/0 (v3 0/0/0) | 0/0/0 (v3 0/0/0) | 0/3 | 0/3 | v3 |

Per-seed totals (v3): seed 0 base 3/9, trained 4/9; seed 1 base 3/9,
trained 4/9; seed 2 base 2/9, trained 4/9. Mean: base 2.67/9, trained
4.00/9. The only seed-to-seed difference is `eval_tool_02` on seed 2
(base 0, trained 1). Held-out `eval_mission_04` (old refusal) is v3-only
and NOT blind-verified.

## Regression check (proven per case, per seed)

The round-1 claim of 0 regressions does NOT hold under the protocol
diagnostic. One regression, on all 3 seeds: `fresh_mission_01` (Bed)
— base passes (spoken "unmade"), trained fails (chat text only, no
speak call). No other scored programmatic cell regresses. This is a
statement about the 21 scored programmatic cases only — it says
nothing about the unscored jokes or about unseen cases, and it is NOT
a blanket claim about the model in general.

Cases where the base passes and the trained model holds the pass:
fresh `fresh_tool_02`, `fresh_tool_06`, `fresh_mission_05`; held-out
`eval_tool_01`, `eval_tool_02` (seeds 0-1), `eval_mission_04`.

## Excluded jokes (9 total, unscored — not failures)

- Fresh (5): `fresh_joke_01` … `fresh_joke_05` — packets prepared
  (`blind-packets/joke-packets.md`, 30 packets, key sealed), UNSCORED.
- Held-out (4): `eval_joke_01` … `eval_joke_04` — unscored.
- Until the fresh jokes are blind-scored (seed 0 only, per the frozen
  protocol amendment), no 17-case total exists and none is claimed.

## How to verify any cell

`score-receipts.json` has one entry per cell: set, case, seed, arm,
v3 score, corrected score, scoring method, source file, source SHA-256,
the v3 detail string, and (for the three diagnostic cases) the
diagnostic evidence string. Recompute example (fresh base seed 0):

```
python3 -c "import json; d=json.load(open('eval_results/base-glimmer_fresh_seed0.json')); print([(r['id'], r['score']) for r in d['results'] if r['category']!='jokes'])"
```

Source file SHA-256 values are recorded per cell in the receipts file.
