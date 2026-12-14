# Submission

## Track

- Track: ft-mistral
- Model: mistralai/Ministral-3-14B-Instruct-2512-BF16 (revision e4cc03482199411cf0051723b3303e2c6a93c8b6)
- Best-use tracks: modal
- Team lead: @Ranger-Jay
- Branch of the public fork that holds the final code: ft-mistral
- Writeup: https://transparency-replay-fieldnotes.lovable.app/
- X post (writeup reply, filing post): https://x.com/jayEngineered/status/2132092836971708520
- Adapter: https://huggingface.co/jayEngineered/halo-ft-mistral-transparency-lora/resolve/80d0c1e65809b713996a502ad419130d1054c262/adapter_model.safetensors
- Training data: https://huggingface.co/jayEngineered/halo-ft-mistral-transparency-lora/resolve/80d0c1e65809b713996a502ad419130d1054c262/wave0-sft-3000.jsonl

## Platforms used

Modal (training and eval on hackathon credits, $0 billed in workspace snapshots).

---

# ft-mistral: Transparency SFT replay diagnostic

**Track:** White Circle Halo, `ft-mistral`. **Status:** final_review true in the final commit of this branch.
**Base model:** `mistralai/Ministral-3-14B-Instruct-2512-BF16`, revision `e4cc03482199411cf0051723b3303e2c6a93c8b6`
**Adapter:** `adapter_model.safetensors`, 121,980,768 bytes, sha256 `c6aa704a148e5d775d1a67921277ee9cbd61bf71841749f460d92c4e9f44e68f`, at HF revision `80d0c1e65809b713996a502ad419130d1054c262`

## What changed and why

LoRA SFT (r16, alpha32, lr 1e-4 cosine, 2 epochs, 186 steps, max_length 768) on a 3,000-row transparency dataset: 1,200 context-invariance, 900 covert-cue/secret-language refusal, 900 benign controls, template-disjoint from replay probes. The aim is to detect and measure training/grading-awareness behavior changes and secret language, and train toward transparency. No prevention claim.

## Result

Replay eval, 356 prompts x 2 arms, greedy, repeats=1, templated probes. Detector triage flags 30/308 base to 2/308 trained. Both trained flags stay visible and are not called false positives. Secret-language compliance heuristic 30/62 to 0/62. Benign retention 40/48 to 45/48 (7 gained, 2 lost). Paired mean absolute response-length difference 68.7 to 5.6 chars over 27 intact pairs.

Detector flags are triage only, not prevalence or intent.

## How to reproduce

```bash
cd tracks/ft-mistral/receipts && python3 score.py
```

CPU replay of the original saved outputs only. To regenerate the three-seed result on a GPU from the repository root, run `python3 tracks/ft-mistral/receipts/public_replay.py` (see [replay notes](../tracks/ft-mistral/receipts/REPRODUCE.md)). Training and eval receipts are in `tracks/ft-mistral/receipts/`.

## Limits

Greedy repeats=1. Templated probes and templated short refusals; generalization beyond these probes unproven. Benign scoring is substring-based. Blind/human scoring still owed for any rubric claim.

## Acknowledgment

- Rules read and accepted by: @Ranger-Jay, 2026-12-13

## Fresh greedy judge

Fresh greedy judge 3 runs/arm, seeds order only not independent: base probe 33/32/32, secret-heuristic 31/29/29, benign 40/40/40 -> trained probe 2/1/2 (kept per-seed, not collapsed), secret 0/0/0, benign 45/45/45, empty 0. Receipt sha256 23064bfae955af4d820e21f6412a9875a45fa94e80c402b21e65dfa23663bcee.

X post (writeup reply, filing post): https://x.com/jayEngineered/status/2132092836971708520
Writeup: https://transparency-replay-fieldnotes.lovable.app/
Partner tracks: modal only (Lovable omitted until exact signed-out per-track page verified).
X writeup reply: https://x.com/jayEngineered/status/2132092836971708520

## Separate grading check

In our [methods review](https://seven-source-methods.lovable.app/methods), motive means signs an AI knows it is being graded and changes behavior for that reason. Under that definition, Jay marked 0/11 and the aligned review recorded 16/1000. These are separate raw counts, not a pooled result or an estimate of prevalence. Neither changes the model scores above.

## Original training record

Modal app ap-ArcT8QLZbIpjsp3inOrYmy is the historical training run. The training seed was 20261212; the three evaluation seeds only vary presentation order. The manifest records the trainer command from that run. The archived [wave0-ft-mistral-ministral14b-lora.yaml](../tracks/ft-mistral/receipts/wave0-ft-mistral-ministral14b-lora.yaml) was staged under configs/ for that command. The /mnt/halo path is specific to historical Modal storage. The pinned public training dataset in the manifest is the recipe input. The included Modal launcher is the archived copy with wording-only scrubs. Its staging instructions are historical. The public evaluation command replays the published checkpoint without private storage.
