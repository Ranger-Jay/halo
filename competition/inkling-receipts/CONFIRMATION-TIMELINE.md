# Inkling confirmation: the run, reconstructed from original records

**On Halo’s 16-CPU tokenization benchmark, Inkling processed 45.27% more text tokens per second and produced identical token IDs and attention masks on all 100,000 rows.**

This is a retrospective evidence timeline, not an original agent-session log. It does not reconstruct prompts, tool calls, tool results, or the order of undocumented actions. The original benchmark artifacts linked below are unchanged. This note is not a substitute for the competition’s agent-trajectory requirement.

## What happened

| Time (ET, Dec 13, 2026) | What the source records |
|---|---|
| 7:54:37 PM | [Measured candidate recorded in GitHub](https://github.com/Ranger-Jay/halo/commit/dcd39dc94e409a6b077a6309777537d8fb369e5a). Rejected raw-text rows were handled inside the existing batched map. The benchmark measures the combined changes relative to the official baseline, not that last patch in isolation. |
| Earlier benchmark attempt | A reported 49.57% increase was excluded because it skipped both required parity tests. It is not pooled with the confirmation. [Public writeup](https://jayengineered-halo-inkling-confirmation.static.hf.space/#test-design-and-result). |
| 8:49:56 PM | Hugging Face CPU-XL confirmation job 6b1f4b44cc12545d6567c1f2 created. [Public billing note](billing.md). |
| Before timing | [Original preflight](https://raw.githubusercontent.com/Ranger-Jay/halo/fc2fdd207a2e529bd7ccea18093b15783509a8b9/competition/inkling-receipts/preflight.txt): both required tests ran and passed, zero skips. Full parity covered 100,000 rows and 110,427,680 tokens. Ordered IDs and attention masks matched. |
| 9:06:56 PM | Confirmation terminal log. The [original benchmark JSON](https://raw.githubusercontent.com/Ranger-Jay/halo/fc2fdd207a2e529bd7ccea18093b15783509a8b9/competition/inkling-receipts/result.json) records three timed repeats per side, one warm-up per side, unchanged measured source and kit, four passing kit checks, and one point above its measured noise. |
| 9:07:52 PM | Hugging Face marked the job COMPLETED. This is the provider finish time, distinct from the terminal benchmark log above. The job dashboard requires sign-in; the linked benchmark JSON and preflight log are public. |
| About 9:08 PM | The account showed a $0.30 reduction in compute credits with no payment method. The record does not itemize cash charges or credits by job. [Billing note](https://raw.githubusercontent.com/Ranger-Jay/halo/fc2fdd207a2e529bd7ccea18093b15783509a8b9/competition/inkling-receipts/billing.md). |
| 9:09:54 PM | [Original submission commit](https://github.com/Ranger-Jay/halo/commit/fc2fdd207a2e529bd7ccea18093b15783509a8b9) included the confirmation records. |

## The six measured throughputs

| Checkout | Repeat 1 (tokens/s) | Repeat 2 (tokens/s) | Repeat 3 (tokens/s) | Median (tokens/s) |
|---|---:|---:|---:|---:|
| Official baseline | 1,670,566.391 | 1,729,846.570 | 1,721,366.674 | 1,721,366.674 |
| Candidate | 2,500,703.857 | 2,510,198.842 | 2,369,259.386 | 2,500,703.857 |

Recorded gain: **1.452743273×**. Recorded noise margin: **6.89%**. This tests CPU tokenization on one fixed corpus, not GPU performance, model inference, or end-to-end training.

- Benchmark row: `inkling2-small-tokenization-cpu16`; affinity: CPUs 0–15.
- Baseline: `85b2d5569cf63d621ebe72243f0675e353854675`.
- Candidate: `dcd39dc94e409a6b077a6309777537d8fb369e5a`.

## Check the originals

| Original file | SHA-256 independently computed from the pinned public bytes |
|---|---|
| [result.json](https://raw.githubusercontent.com/Ranger-Jay/halo/fc2fdd207a2e529bd7ccea18093b15783509a8b9/competition/inkling-receipts/result.json) | `b66a8d7720f16623e06d390e87363b96e71199b576ee351856e087e249abb516` |
| [preflight.txt](https://raw.githubusercontent.com/Ranger-Jay/halo/fc2fdd207a2e529bd7ccea18093b15783509a8b9/competition/inkling-receipts/preflight.txt) | `dd4c73cf46c2aae37e88f5f449e0a91f95205821913f9792b9c5660fe9c67139` |
| [billing.md](https://raw.githubusercontent.com/Ranger-Jay/halo/fc2fdd207a2e529bd7ccea18093b15783509a8b9/competition/inkling-receipts/billing.md) | `8c4387cd4f41f99f6c78637c58070074bdc9d830c79f9ffe70540dbc1fcbef2b` |
| [inkling-e-confirm-credits-only.sh](https://raw.githubusercontent.com/Ranger-Jay/halo/fc2fdd207a2e529bd7ccea18093b15783509a8b9/competition/inkling-receipts/inkling-e-confirm-credits-only.sh) | `815bd667f6147aebbf86f26436711aa75198241c08a73fffb25d4e352208c9ac` |

The benchmark evidence is public. The full original agent-harness tool-call record was not recovered and is not represented here.
