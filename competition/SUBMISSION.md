# Same model. Same tokens. 45.27% more tokens per second.

- Branch of the public fork that holds the final code: opt-inkling

**Team lead:** @Ranger-Jay

We measured a 45.27% improvement in Halo’s Inkling CPU tokenization benchmark, from 1.721 million to 2.501 million text tokens per second. The result beat this run’s 6.89% noise margin. Both checkouts produced identical ordered token IDs and attention masks across the full 100,000-row sample.

## What changed

The CPU path batches raw text before tokenization. Our change rejects invalid rows inside that existing batched map instead of walking the resulting table again just to drop them. It leaves valid rows in their original order and preserves truncation and end-of-sequence behavior. The measured difference includes prior batching and Arrow-width work; the test does not isolate the last patch.

## Test design and result

The Halo kit ran with 16 workers on CPUs 0–15. It interleaved three timed repeats per checkout after one discarded warm-up per checkout. The independent preflight ran two required regression tests with zero skips, then checked IDs and masks for 110,427,680 tokens. Input identity, output digests, cold launches and whole-launch checks all passed. Kit and measured source were unmodified during timing.

| text tokens/sec | Repeat 1 | Repeat 2 | Repeat 3 | Median |
|---|---:|---:|---:|---:|
| Official base | 1,670,566 | 1,729,847 | 1,721,367 | 1,721,367 |
| Candidate | 2,500,704 | 2,510,199 | 2,369,259 | 2,500,704 |

An earlier job showed +49.57% but skipped both required preflight tests because a fixture tokenizer was missing from cache. We do not use or pool that result. The confirmed gain is 45.27%.

## Reproduce

Run from either clean checkout on the pinned public Halo image. Baseline: 85b2d5569cf63d621ebe72243f0675e353854675. Measured candidate: dcd39dc94e409a6b077a6309777537d8fb369e5a. Use the pinned FineWeb-Edu 100,000-row sample and Inkling-2-Small tokenizer as specified in the Halo reference row.

    python scripts/benchmarks/reference/compare.py measure inkling2-small-tokenization-cpu16

For the paired experiment, replace measure with run and add --base 85b2d5569cf63d621ebe72243f0675e353854675 --repeats 3. The repository includes the complete reference-kit JSON and exact confirmation runner. See the [confirmation timeline and original records](inkling-receipts/CONFIRMATION-TIMELINE.md).

## Platforms used and limits

Hugging Face Jobs provided the 16-vCPU CPU-XL environment. Its dashboard showed $0.30 deducted in compute credits over the confirmation window and no payment method. The dashboard is aggregate, not a job-level invoice. The test covers CPU tokenization on one fixed corpus, not GPU performance, inference, or end-to-end training.

## Supplemental parity check

Firecrawl retrieved the Tokenizers reference used to design a separate, untimed validation after the original filing. The pinned Inkling tokenizer produced identical token IDs and attention masks in 36 configurations on a 14-input test set. See the [test, receipt, and source notes](inkling-partner-validation/FIRECRAWL.md). Firecrawl was not part of the original benchmark.

[Platforms used and the separate exploratory probe](inkling-partner-validation/PLATFORMS.md).

## Comparing the two checkouts

For the two standalone measure calls, give the base and candidate their own empty scratch directories with --root. Keep the same benchmark row and inputs. Check that batch_digests_sha256 agrees in the two REFERENCE_RESULT lines before comparing speed. Run the paired three-repeat comparison from the candidate checkout with the recorded base_commit and its own scratch root.

## Agent log export

During the hackathon, we recovered original OpenAI Codex tool calls and results for FT-Meta. The OpenAI Dot export we tested didn't include Inkling's full tool-call history. That's why we plan to build an open-source extractor that saves the calls and results each harness exposes and flags gaps in the record.

[Benchmark run records](inkling-receipts/) include the original result JSON, preflight log, and runner. The [confirmation timeline](inkling-receipts/CONFIRMATION-TIMELINE.md) is reconstructed from those records, not a coding-session log.
