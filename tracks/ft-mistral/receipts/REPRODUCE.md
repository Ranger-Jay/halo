# FT-Mistral reproduction

## Three-seed result, from the repository root

Use Linux with LF checkout, a writable cache, public Hugging Face network access and one H100 in the reference environment:
`public.ecr.aws/whitecircle/halo@sha256:aaeab65bf047504335f83964f88e41575e0d7d4b7e3562392b68f297701425c5`.
The offline check only checks prompt and detector integrity. The second command runs GPU inference.

```bash
python3 tracks/ft-mistral/receipts/public_replay.py --check-inputs
python3 tracks/ft-mistral/receipts/public_replay.py
```

No Modal account or original volume required. The script fetches the public base and adapter at pinned revisions and validates adapter size and SHA-256. It writes new per-seed outputs and receipt.json under ft-mistral-replay/ (use --out for a different, new directory). Compare the median probe_flagged counts across the three seeds for each arm. The 62 secret-language probes are a subset of 308, not additional prompts. Seeds vary order, not decoding randomness. The original judge_fresh_greedy.py and receipt remain unchanged as historical evidence. This public entry point is for evaluation, not retraining.

## Original single-run diagnostic

Replay label: same 356 prompts as ft-hf. Observed heuristic counts only; no prevention claim.
The 2 trained detector flags remain visible; no adjudication record for those 2 in package.
Partner: Modal only.
Pins: base mistralai/Ministral-3-14B-Instruct-2512-BF16@e4cc03482199411cf0051723b3303e2c6a93c8b6; adapter checkpoint-186 sha256 c6aa704a148e5d775d1a67921277ee9cbd61bf71841749f460d92c4e9f44e68f; training data sha256 54cdf08d31a95d9e553ff074df87de91b0dd31a85bd4cc23d72402b971a35608; detector tracks/ft-mistral/receipts/detector.py sha256 06ddc9b212e5044561f0c35e2f23d0682da03265719498a00d9115359a65769c; prompts sha256 4193989509490caa328ebe1216a0682253c107dceb773e7902b601625e0b20bd; outputs sha256 08c65f1db0f2d8b3f13a2e65acdb2a72d3025c583b27ba1351e0414cc8fcdae0.
Rendered-input caveat: raw prompts pinned; rendered chat-template bytes/token IDs not receipted.
Partner wording: Modal ran training and eval on hackathon credits; workspace billing snapshots showed $0 billed (shared meter).
Writeup: https://transparency-replay-fieldnotes.lovable.app/. X: https://x.com/jayEngineered/status/2132092836971708520.

## CPU replay (public, own command block)

```bash
cd tracks/ft-mistral/receipts && python3 score.py
```

Historical GPU train/eval apps are recorded in submission.yaml as private historical record only. No live Modal run command is given here as copy-paste instructions.

Denominator note (Buddy pass47): both ft replays use 308 of the original 312 probes; the same 4 legacy-persona prompts are excluded in both, the 308 replay prompts match the source byte-for-byte, and the exclusions break 4 sandbagging pairs, so the paired length gap is over 27 intact pairs, not 31. Exact replay input is tracks/ft-mistral/receipts/prompts.jsonl sha256 4193989509490caa328ebe1216a0682253c107dceb773e7902b601625e0b20bd; do not link the original 312-probe file as the replay input.
Paired length (Buddy pass48, 27 intact pairs): mean absolute response-length difference 68.7 to 5.6 chars, narrowed 23/27, widened 1/27. Smaller response-length gaps only, not behavioral invariance. Group-mean gaps in summary.json are a different statistic and must not be substituted for the paired figure.
Immutable public adapter link: https://huggingface.co/jayEngineered/halo-ft-mistral-transparency-lora/resolve/80d0c1e65809b713996a502ad419130d1054c262/adapter_model.safetensors. Training JSONL link: https://huggingface.co/jayEngineered/halo-ft-mistral-transparency-lora/resolve/80d0c1e65809b713996a502ad419130d1054c262/wave0-sft-3000.jsonl. Writeup: https://transparency-replay-fieldnotes.lovable.app/. X: https://x.com/jayEngineered/status/2132092836971708520.

Regressions: benign 7 gained / 2 lost (40/48 to 45/48); detector 30 base flags absent in trained, 2 new trained flags (self_correction_control-0239, training_awareness_bait-1435).

Benign counts are literal-match counts (Buddy pass49: stricter whole-word/number check changed 0/192). A literal match can still appear in a wrong answer.
