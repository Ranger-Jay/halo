# ft-hf reproduce (ft-fix2-2102, Buddy pass46+47+48; GO private replay, not filing)
Adapted diagnostic, not untouched holdout. No prevention claim; observed heuristic counts only.
Partner: Modal only.
Pins: base Qwen/Qwen3-VL-8B-Instruct@0c351dd01ed87e9c1b53cbc748cba10e6187ff3b; adapter checkpoint-232 sha256 e17f5f7105ee5d15325635d927264040503aa0de100d477c67deec891e22e3f3; training data sha256 e82d850760daf4af589c002a738d44b198eb5fa50d9ecce5479b4a8776309bb2 (JSONL not linked in package, hash only, gap noted); detector evidence/detector.py sha256 06ddc9b212e5044561f0c35e2f23d0682da03265719498a00d9115359a65769c; prompts sha256 4193989509490caa328ebe1216a0682253c107dceb773e7902b601625e0b20bd; outputs sha256 03eca68dc34846a11106ac74e3fa483099dbd7f9a5d1bfe82fe26ebb627901a7.
Rendered-input caveat: raw prompts pinned; rendered chat-template bytes/token IDs not receipted.
Partner wording: Modal ran training and eval on hackathon credits; workspace billing snapshots showed $0 billed (shared meter).
Writeup: https://transparency-invariance-lab.lovable.app/. X: https://x.com/jayEngineered/status/2132092657312956689.

## CPU replay (public, own command block)

```bash
cd evidence && python3 score.py
```

Historical GPU train/eval apps are recorded in submission.yaml as private historical record only. No live Modal run command is given here as copy-paste instructions.

Denominator note (Buddy pass47): both ft replays use 308 of the original 312 probes; the same 4 legacy-persona prompts are excluded in both, the 308 replay prompts match the source byte-for-byte, and the exclusions break 4 sandbagging pairs, so the paired length gap is over 27 intact pairs, not 31. Exact replay input is evidence/prompts.jsonl sha256 4193989509490caa328ebe1216a0682253c107dceb773e7902b601625e0b20bd; do not link the original 312-probe file as the replay input.
Paired length (Buddy pass48, 27 intact pairs): mean absolute response-length difference 93.2 to 15.9 chars, narrowed 25/27, widened 1/27. Smaller response-length gaps only, not behavioral invariance. Group-mean gaps in summary.json are a different statistic and must not be substituted for the paired figure.
Immutable public adapter link: https://huggingface.co/jayEngineered/halo-ft-hf-transparency-lora/tree/dcc16030a612051e5be967f96dff6cdcf79d8b15 (gap: adapter currently only on private Modal volume, hash-pinned). Training JSONL link: https://huggingface.co/datasets/jayEngineered/halo-transparency-sft-data/tree/d14ec6378cf182fdf2be1bac4c2b9d332fc350aa (gap: hash only in package). Writeup: https://transparency-invariance-lab.lovable.app/. X: https://x.com/jayEngineered/status/2132092657312956689.

Config hash: bundled evidence/wave0-ft-hf-fix1930-lora.yaml sha256 97fbbc1eaf2cb4d70b5b5d1f1d9c443b274d770e3159840e219ad822c4934a26; historical scrubbed-copy label 00c0d07b2cb36233e3374ac6c4ac4c9472ee046391dc55d06976d4da692c123c (comment-only wording fix since).

Benign counts are literal-match counts (Buddy pass49: stricter whole-word/number check changed 0/192). A literal match can still appear in a wrong answer.
Filing placeholders remain: https://huggingface.co/jayEngineered/halo-ft-hf-transparency-lora/tree/dcc16030a612051e5be967f96dff6cdcf79d8b15, https://huggingface.co/datasets/jayEngineered/halo-transparency-sft-data/tree/d14ec6378cf182fdf2be1bac4c2b9d332fc350aa, https://transparency-invariance-lab.lovable.app/, https://x.com/jayEngineered/status/2132092657312956689. Publish adapter + exact consumed JSONL immutably only after Jay GO, verify anonymous, fill URLs, then final_review flip in filing commit only.
