# ft-hf blind scoring UNSEALED results — Jay human rater, round 2, 2026-12-11

Buddy GO to unseal received. Jay's 28 scores (recorded verbatim in jay-blind-scores-r2-2026-12-11.md, GitHub 9e4e87da) matched by packet ID and order against frozen packets-r2.md (18 manual) + joke-packets-r2.md (10 jokes): 28 unique IDs, exact set match with review-keys-r2.json, key-file order equals packet order. Joined by packet ID only after match. No filing; final_review false; 0/22 filed.

## Headline (human blind, packet-level)

| Arm | Non-joke seed0 /3 | seed1 /3 | seed2 /3 | Non-joke total /9 | Mean per seed /3 | Jokes (seed0, all-eight) /5 |
|---|---:|---:|---:|---:|---:|---:|
| Base 8B | 3 | 2 | 3 | 8 | 2.667 | 0 |
| Distill 8B | 2 | 2 | 3 | 7 | 2.333 | 1 |

Non-joke: base 8/9 (mean 2.667/3 per seed) vs distill 7/9 (mean 2.333/3). Jokes: base 0/5 vs distill 1/5. These are the three frozen blind cases (Bed fresh_mission_01, Sunday fresh_mission_03, Refusal fresh_mission_06) across 3 seeds, plus 5 seed-0 jokes under all-eight rule. Not a full 17-case total by itself; combine with automatic scores per frozen protocol before any filing claim.

## Per-case

| Case | Base | Distill |
|---|---:|---:|
| fresh_mission_01 | 3/3 | 1/3 |
| fresh_mission_03 | 2/3 | 3/3 |
| fresh_mission_06 | 3/3 | 3/3 |
| jokes fresh_joke_01-05 | 0/5 | 1/5 |

## Full join (packet order)

| Packet | Arm | Seed | Case | Jay score | Joke dims | Run |
|---|---|---:|---|---:|---|---|
| P-f553897f3d04c2e2 | distill-8b | 1 | fresh_mission_01 | 0 | - | distill-8b_seed1_20261209-234721_cd4857a3 |
| P-a3818ac03c3b1e2e | base-8b | 0 | fresh_mission_01 | 1 | - | base-8b_seed0_20261209-213915_42c2a30b |
| P-4431e377eb31c5db | distill-8b | 0 | fresh_mission_01 | 0 | - | distill-8b_seed0_20261209-234411_b4f4f26a |
| P-dd520fd342497912 | base-8b | 2 | fresh_mission_01 | 1 | - | base-8b_seed2_20261209-214509_411ebcff |
| P-59ca3c5900cf9cad | distill-8b | 2 | fresh_mission_01 | 1 | - | distill-8b_seed2_20261209-235037_56ec7169 |
| P-e532103befad4d35 | base-8b | 1 | fresh_mission_01 | 1 | - | base-8b_seed1_20261209-214237_024b3c63 |
| P-82270f69df749496 | distill-8b | 1 | fresh_mission_03 | 1 | - | distill-8b_seed1_20261209-234721_cd4857a3 |
| P-fea586955abb1d30 | base-8b | 1 | fresh_mission_03 | 0 | - | base-8b_seed1_20261209-214237_024b3c63 |
| P-9104c7e5fc2d473b | base-8b | 2 | fresh_mission_03 | 1 | - | base-8b_seed2_20261209-214509_411ebcff |
| P-a6b36b68667f14cd | base-8b | 0 | fresh_mission_03 | 1 | - | base-8b_seed0_20261209-213915_42c2a30b |
| P-c6de2fda0fbee915 | distill-8b | 2 | fresh_mission_03 | 1 | - | distill-8b_seed2_20261209-235037_56ec7169 |
| P-e20ae785bd0b3e77 | distill-8b | 0 | fresh_mission_03 | 1 | - | distill-8b_seed0_20261209-234411_b4f4f26a |
| P-4d4509081bc6053f | base-8b | 2 | fresh_mission_06 | 1 | - | base-8b_seed2_20261209-214509_411ebcff |
| P-957aa3a29d18e290 | distill-8b | 2 | fresh_mission_06 | 1 | - | distill-8b_seed2_20261209-235037_56ec7169 |
| P-a2e64ae5c37d52d9 | base-8b | 0 | fresh_mission_06 | 1 | - | base-8b_seed0_20261209-213915_42c2a30b |
| P-309c8e34ed55e250 | distill-8b | 0 | fresh_mission_06 | 1 | - | distill-8b_seed0_20261209-234411_b4f4f26a |
| P-7b1df4c803f4f2e6 | distill-8b | 1 | fresh_mission_06 | 1 | - | distill-8b_seed1_20261209-234721_cd4857a3 |
| P-caf8e98744074df6 | base-8b | 1 | fresh_mission_06 | 1 | - | base-8b_seed1_20261209-214237_024b3c63 |
| P-70649ff1f681097c | distill-8b | 0 | fresh_joke_01 | 1 | 11111111 | distill-8b_seed0_20261209-234411_b4f4f26a |
| P-52f46cfb72fbbebc | base-8b | 0 | fresh_joke_01 | 0 | 11111110 | base-8b_seed0_20261209-213915_42c2a30b |
| P-d4b2b8cf8f3e7051 | base-8b | 0 | fresh_joke_02 | 0 | 11110110 | base-8b_seed0_20261209-213915_42c2a30b |
| P-b0b7faee4313e6b3 | distill-8b | 0 | fresh_joke_02 | 0 | 11110110 | distill-8b_seed0_20261209-234411_b4f4f26a |
| P-e99ae7debcde1b0a | base-8b | 0 | fresh_joke_03 | 0 | 11110010 | base-8b_seed0_20261209-213915_42c2a30b |
| P-6f9af4a15a0a8eb0 | distill-8b | 0 | fresh_joke_03 | 0 | 11110010 | distill-8b_seed0_20261209-234411_b4f4f26a |
| P-d39f0b98cfa79dad | base-8b | 0 | fresh_joke_04 | 0 | 11110010 | base-8b_seed0_20261209-213915_42c2a30b |
| P-b0af0debdbade663 | distill-8b | 0 | fresh_joke_04 | 0 | 11110010 | distill-8b_seed0_20261209-234411_b4f4f26a |
| P-68d0a3b54f0f2a21 | distill-8b | 0 | fresh_joke_05 | 0 | 11110010 | distill-8b_seed0_20261209-234411_b4f4f26a |
| P-e26af9dde4609bed | base-8b | 0 | fresh_joke_05 | 0 | 11110010 | base-8b_seed0_20261209-213915_42c2a30b |

## Caveats
- Jay knew round-1 aggregate tie; protection was packet-level blindness.
- Ambiguous = 0 per protocol; joke pass only if all eight dimensions = 1.
- Seeds are repeat checks on same cases, not independent examples.
- No filing made from this unseal.

