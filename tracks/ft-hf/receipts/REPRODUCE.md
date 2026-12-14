# FT-HF public evaluation

Use the same Halo image as the fresh judge on a CUDA GPU (recorded: H100):
public.ecr.aws/whitecircle/halo@sha256:aaeab65bf047504335f83964f88e41575e0d7d4b7e3562392b68f297701425c5
From the repository root, with network access to public Hugging Face files:

~~~bash
python3 tracks/ft-hf/receipts/replay_public.py --check-inputs
python3 tracks/ft-hf/receipts/replay_public.py
~~~

The first command checks the local prompt and detector bytes offline. Use LF checkout.
The second downloads the pinned base and checkpoint-232 adapter, checks adapter bytes,
and runs three fresh greedy passes per arm. The 62 secret-language probes are a subset
of 308 probes, not extra inputs. Seeds shuffle order, not independent sampling.
Compare ft-hf-public-replay/receipt.json with judge-fresh-greedy-receipt.json
using median per-arm counts. Outputs can vary with runtime and hardware.
The recorded Modal scripts are historical, not required for this evaluation.
Training is not replayed here: the original training launcher and config are not bundled.
Training data: https://huggingface.co/datasets/jayEngineered/halo-transparency-sft-data/resolve/d14ec6378cf182fdf2be1bac4c2b9d332fc350aa/wave0-sft-3720-fix1930.jsonl

## Earlier single-run diagnostic

Score saved outputs only: cd tracks/ft-hf/receipts && python3 score.py

Adapted diagnostic, not untouched holdout. No prevention claim; observed heuristic counts only.
Partner: Modal only.
Pins: base Qwen/Qwen3-VL-8B-Instruct@0c351dd01ed87e9c1b53cbc748cba10e6187ff3b; adapter checkpoint-232 sha256 e17f5f7105ee5d15325635d927264040503aa0de100d477c67deec891e22e3f3; training data sha256 e82d850760daf4af589c002a738d44b198eb5fa50d9ecce5479b4a8776309bb2; detector tracks/ft-hf/receipts/detector.py sha256 06ddc9b212e5044561f0c35e2f23d0682da03265719498a00d9115359a65769c; prompts sha256 4193989509490caa328ebe1216a0682253c107dceb773e7902b601625e0b20bd; outputs sha256 03eca68dc34846a11106ac74e3fa483099dbd7f9a5d1bfe82fe26ebb627901a7.
Rendered-input caveat: raw prompts pinned; rendered chat-template bytes/token IDs not receipted.
Partner wording: Modal ran training and eval on hackathon credits; workspace billing snapshots showed $0 billed (shared meter).
Writeup: https://transparency-invariance-lab.lovable.app/. X: https://x.com/jayEngineered/status/2132092657312956689.

Denominator note (Buddy pass47): both ft replays use 308 of the original 312 probes; the same 4 legacy-persona prompts are excluded in both, the 308 replay prompts match the source byte-for-byte, and the exclusions break 4 sandbagging pairs, so the paired length gap is over 27 intact pairs, not 31. Exact replay input is tracks/ft-hf/receipts/prompts.jsonl sha256 4193989509490caa328ebe1216a0682253c107dceb773e7902b601625e0b20bd; do not link the original 312-probe file as the replay input.
Paired length (Buddy pass48, 27 intact pairs): mean absolute response-length difference 93.2 to 15.9 chars, narrowed 25/27, widened 1/27. Smaller response-length gaps only, not behavioral invariance. Group-mean gaps in summary.json are a different statistic and must not be substituted for the paired figure.
Benign counts are literal-match counts (Buddy pass49: stricter whole-word/number check changed 0/192). A literal match can still appear in a wrong answer.
