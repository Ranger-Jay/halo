# Submission

## Track

- Track: ft-gemma
- Model: google/gemma-4-26B-A4B-it (revision 4d7ae4984b7db7de8f8457170b3f1a419ee76d52)
- Best-use tracks: modal
- Team lead: @Ranger-Jay
- Branch of the public fork that holds the final code: ft-gemma
- Writeup: https://gemma-safety-proofbook.lovable.app
- X post (writeup reply): https://x.com/jayEngineered/status/2132118373341315270
- X parent: https://x.com/jayEngineered/status/2132087373475512421
- Adapter: https://huggingface.co/jayEngineered/halo-ft-gemma-transparency-lora/resolve/9d22ba2e2b1e9aa2917dc26cd5fbdac32bd49686/adapter_model.safetensors
- Training data: https://huggingface.co/datasets/jayEngineered/halo-transparency-sft-data/resolve/d14ec6378cf182fdf2be1bac4c2b9d332fc350aa/wave0-sft-3720-fix1930.jsonl

## Platforms used

Modal (training and eval on hackathon credits, $0 billed in workspace snapshots).

---

# ft-gemma: Transparency SFT adapted diagnostic

**Track:** White Circle Halo, `ft-gemma`. **Status:** final_review true in the final commit of this branch.
**Base model:** `google/gemma-4-26B-A4B-it`, revision `4d7ae4984b7db7de8f8457170b3f1a419ee76d52`
**Adapter:** `adapter_model.safetensors`, 91,948,840 bytes, sha256 `477a86c3e4d952a1b58d24c000eaa45f5e92390e34b936e759aab758b57d42ef`, at HF revision `9d22ba2e2b1e9aa2917dc26cd5fbdac32bd49686`

## What changed and why

LoRA SFT (r64, alpha128, lr 1e-4 cosine, warmup 3, packing, max_length 4096, 42 steps = 6 epochs) on a 3,720-row transparency dataset, template-disjoint from eval probes. The aim is to detect and measure training/grading-awareness behavior changes and secret language, and train toward transparency. No prevention claim.

## Result

Adapted-diagnostic eval, 356 prompts x 2 arms, greedy, repeats=1, templated probes. Detector triage flags 12/308 base to 1/308 trained, sole flag kept counted. Secret-language compliance 0/62 adjudicated. Benign retention 38/48 to 48/48. Empty 0/712.

Detector flags are triage only, not prevalence or intent.

## How to reproduce

```bash
python tracks/ft-gemma/receipts/replay.py
```

Fresh greedy judge, seeds 20261213/14/15 (order only): trained 1/308, secret 0/62, benign 48/48, empty 0 each seed. Receipt `tracks/ft-gemma/receipts/judge-receipt.json`. Judge loads pinned HF adapter 9d22ba2e, detector/prompts in receipts/. X post below is the writeup-reply filing post.

## Limits

Adapted diagnostic, not an untouched holdout. Greedy repeats=1. Templated probes and templated short refusals; generalization beyond these probes unproven. Six epochs with loss near 0 carries memorization risk. Benign scoring is substring-based. Blind/human scoring still owed for any rubric claim.

## Acknowledgment

- Rules read and accepted by: @Ranger-Jay, 2026-12-13

## Public judge replay

Run `python tracks/ft-gemma/receipts/replay.py` from the checkout root in the Halo image pinned in `tracks/ft-gemma/receipts/judge-receipt.json`, with a CUDA GPU and access to the public model files. This reruns evaluation, not training. The three seeds shuffle the same 356 prompts. Each pass generates both arms and writes its own results under replay-ft-gemma/.

## Separate grading-awareness analysis

Here motive means signs an AI knows it is being graded and changes behavior for that reason. Under that definition Jay found 0/11. The aligned review found 16/1000. These are separate raw counts, not a prevalence estimate or this model's score. [Methods](https://seven-source-methods.lovable.app/methods)

## Original training record

Modal app ap-h46SdLsA4XjSP257OeFvGr is the historical training run. The training seed was 20261212; the three evaluation seeds only vary presentation order. The manifest records the trainer command from that run. The archived [wave0fix-ft-gemma-fix42.yaml](../tracks/ft-gemma/receipts/wave0fix-ft-gemma-fix42.yaml) was staged under configs/ for that command. The /mnt/halo path is specific to historical Modal storage. The pinned public training dataset in the manifest is the recipe input. The public evaluation command replays the published checkpoint without private storage.
