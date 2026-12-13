# Submission

## Track

- Track: opt-gpt-oss
- Model: openai/gpt-oss-20b (revision 6cee5e81ee83917806bbde320786a8fb61efebee)
- Category (optimization tracks): tokenization
- Reference row (optimization tracks): gpt-oss-20b-tokenization-cpu16
- Best-use tracks: modal, lovable
- Team lead: @Ranger-Jay
- Branch of the public fork that holds the final code: opt-gpt-oss
- Writeup: https://mouse-cosmic-home.lovable.app/opt-writeup

## Platforms used

Modal (CPU measurement host, 16 pinned CPUs, 32 GiB, no GPU used), Lovable (public writeup page).

## What changed and why

Two stacked changes against the base commit. First, batched tokenization (already filed on sibling rows): the raw-text bake encodes each ~1000-row batch in one tokenizer(list) call. Second, Candidate C: the batched processor no longer asks the tokenizer for an attention mask or token type ids it discards (return_attention_mask=False, return_token_type_ids=False), and the text bake stores input_ids at int32 and the all-ones attention_mask at int8 via pinned Arrow features instead of the inferred int64 widths, with a cache-key extra so no stale int64-width artifact is served. The map write and the rejected-row filter rewrite therefore move roughly a third of the Arrow bytes (~1.66GB to ~0.52GB per 104M tokens). Token ids and mask values are unchanged: the kit batch_digests check passed on every repeat, and unit tests assert identical ids across row/batch/per-string modes, the stored widths, and that the empty-text rejection row is still dropped. The gain is cumulative batched + Candidate C versus the base commit, disclosed as such.

## Result

Median of 3 repeats per side, one pre-registered run, base 85b2d5569cf63d621ebe72243f0675e353854675 versus head 9c7a05de67db32c064c668bc950c486777553ff0:
3,101,341.4 to 3,335,919.5 text-tokens/s, 1.076x (+7.56%), outside the
kit's 6.55% noise margin. All four kit checks passed on every repeat: inputs, batch_digests,
cold_launches, whole_launch. Repeats in order: base 3,061,044.7 / 3,162,639.7 / 3,101,341.4; head 3,332,592.1 / 3,335,919.5 / 3,493,124.9 text-tokens/s.
Receipts committed on this branch: tracks/opt-reusable/candc-receipts/candc-gpt-oss-result.json,
candc-gpt-oss-report.txt, and candc-spike-inkling-measure.json (the disclosed development spike).

## Reproduce

`python scripts/benchmarks/reference/compare.py measure gpt-oss-20b-tokenization-cpu16` on the public Halo image, at the
base commit and at this branch's head. Full comparison: `compare.py run gpt-oss-20b-tokenization-cpu16 --base 85b2d5569cf63d621ebe72243f0675e353854675`.

## Limitations and prior runs

CPU-only row: the gain is specific to the tokenization stage on 16 CPUs and says nothing about GPU throughput. Three repeats on one 100,000-row sample; the repeats are the same sample, not independent data. The gain is cumulative batched tokenization + Candidate C versus the base commit; Candidate C alone was not isolated on this row except through the disclosed inkling spike. Prior runs of the batched wrapper alone on this row were within noise twice and were NOT filed: Dec 9 raw +10.23% against a 23.86% margin and fresh Dec 12 raw +6.16% (3,081,138.8 to 3,270,889.4 text-tokens/s) against an 18.46% margin, kit gain 1.000 both times. This filing is a different, stacked mechanism (Candidate C Arrow-width/mask change on top of batched tokenization), measured in exactly one pre-registered run; prior draws are not pooled. Development spike (disclosed, not evidence): one head-only measure launch on the inkling row at the Candidate C head tokenized in 24.24s against the prior batched head median of 31.817s (-23.8%, past the pre-registered >=4% kill rule), batch digest identical to the prior head (0f087edb94eb900e2b804c5aa2f8a28c69e94128a8d71646e25d48022e999776). The spike gated exactly one pre-registered full run per row (hf, gpt-oss, inkling), sequential, each preceded by a fresh Modal billing capture with billed cost $0.00; no second run and no repeat-until-pass. run.hardware is blank because no GPU was used and no template GPU type applies (see notes).

## Acknowledgment

- Rules read and accepted by: @Ranger-Jay, 2026-12-04
