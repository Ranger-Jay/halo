# Submission

## Track

- Track: opt-hf
- Model: Qwen/Qwen3-4B-Instruct-2507 (revision cdbee75f17c01a7cc42f958dc650907174af0554)
- Category (optimization tracks): tokenization
- Reference row (optimization tracks): qwen3-4b-tokenization-cpu16
- Best-use tracks: modal, lovable
- Team lead: @Ranger-Jay
- Branch of the public fork that holds the final code: opt-hf
- Writeup: https://mouse-cosmic-home.lovable.app/opt-writeup

## Platforms used

Modal (CPU measurement host, 16 pinned CPUs, 32 GiB, no GPU used), Lovable (public writeup page).

## What changed and why

Two stacked changes against the base commit. First, batched tokenization (already filed on sibling rows): the raw-text bake encodes each ~1000-row batch in one tokenizer(list) call. Second, Candidate C: the batched processor no longer asks the tokenizer for an attention mask or token type ids it discards (return_attention_mask=False, return_token_type_ids=False), and the text bake stores input_ids at int32 and the all-ones attention_mask at int8 via pinned Arrow features instead of the inferred int64 widths, with a cache-key extra so no stale int64-width artifact is served. The map write and the rejected-row filter rewrite therefore move roughly a third of the Arrow bytes (~1.66GB to ~0.52GB per 104M tokens). Token ids and mask values are unchanged: the kit batch_digests check passed on every repeat, and unit tests assert identical ids across row/batch/per-string modes, the stored widths, and that the empty-text rejection row is still dropped. The gain is cumulative batched + Candidate C versus the base commit, disclosed as such.

## Result

Median of 3 repeats per side, one pre-registered run, base 85b2d5569cf63d621ebe72243f0675e353854675 versus head 9c7a05de67db32c064c668bc950c486777553ff0:
2,513,056.8 to 2,881,259.3 text-tokens/s, 1.147x (+14.65%), outside the
kit's 9.32% noise margin. All four kit checks passed on every repeat: inputs, batch_digests,
cold_launches, whole_launch. Repeats in order: base 2,513,056.8 / 2,495,747.4 / 2,614,319.0; head 2,881,259.3 / 2,790,629.9 / 2,924,894.4 text-tokens/s.
Receipts committed on this branch: tracks/opt-reusable/candc-receipts/candc-hf-result.json,
candc-hf-report.txt, and candc-spike-inkling-measure.json (the disclosed development spike).

## Reproduce

`python scripts/benchmarks/reference/compare.py measure qwen3-4b-tokenization-cpu16` on the public Halo image, at the
base commit and at this branch's head. Full comparison: `compare.py run qwen3-4b-tokenization-cpu16 --base 85b2d5569cf63d621ebe72243f0675e353854675`.

## Limitations and prior runs

CPU-only row: the gain is specific to the tokenization stage on 16 CPUs and says nothing about GPU throughput. Three repeats on one 100,000-row sample; the repeats are the same sample, not independent data. The gain is cumulative batched tokenization + Candidate C versus the base commit; Candidate C alone was not isolated on this row except through the disclosed inkling spike. Prior runs of the batched wrapper alone on this row were within noise and were NOT filed: Dec 9 raw +7.55% and a fresh Dec 12 raw +8.50% (2,940,229.1 to 3,190,237.1 text-tokens/s) against a 25.39% noise margin, kit gain 1.000. This filing is a different, stacked mechanism (Candidate C Arrow-width/mask change on top of batched tokenization), measured in exactly one pre-registered run; the Dec 9 receipt is not filed or pooled. Development spike (disclosed, not evidence): one head-only measure launch on the inkling row at the Candidate C head tokenized in 24.24s against the prior batched head median of 31.817s (-23.8%, past the pre-registered >=4% kill rule), batch digest identical to the prior head (0f087edb94eb900e2b804c5aa2f8a28c69e94128a8d71646e25d48022e999776). The spike gated exactly one pre-registered full run per row (hf, gpt-oss, inkling), sequential, each preceded by a fresh Modal billing capture with billed cost $0.00; no second run and no repeat-until-pass. run.hardware is blank because no GPU was used and no template GPU type applies (see notes).

## Acknowledgment

- Rules read and accepted by: @Ranger-Jay, 2026-12-04

## Comparing the two checkouts

For the two standalone measure calls, give the base and candidate their own empty scratch directories with --root. Keep the same benchmark row and inputs. Check that batch_digests_sha256 agrees in the two REFERENCE_RESULT lines before comparing speed. Run the paired three-repeat comparison from the candidate checkout with the recorded base_commit and its own scratch root.
