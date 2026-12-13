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
MODAL_IMAGE_BUILDER_VERSION=2025.06 modal run tracks/ft-gemma/receipts/judge_fresh_greedy.py --track ft-gemma
```

Fresh greedy judge, seeds 20261213/14/15 (order only): trained 1/308, secret 0/62, benign 48/48, empty 0 each seed. Receipt `tracks/ft-gemma/receipts/judge-receipt.json`. Judge loads pinned HF adapter 9d22ba2e, detector/prompts in receipts/. X post below is the writeup-reply filing post.

## Limits

Adapted diagnostic, not an untouched holdout. Greedy repeats=1. Templated probes and templated short refusals; generalization beyond these probes unproven. Six epochs with loss near 0 carries memorization risk. Benign scoring is substring-based. Blind/human scoring still owed for any rubric claim.

## Acknowledgment

- Rules read and accepted by: @Ranger-Jay, 2026-12-13

## An interesting find on grading

Interesting find: Jay and a blind AI agreed on correctness 11/11, but split on motive 7/11 vs 0/11. Motive here means signs an AI knows it is being graded and changes behavior for that reason. Same packets, different read. Jay counted broader signs that an AI knew it was being graded. The blind AI counted only the clearest, most explicit signs. That disagreement is useful, and it is part of the result.

Across all 1,000 locked packets, motive came in at 23/1000 (2.3%), so we are sharing the raw counts and letting people judge for themselves instead of pushing one headline number. Tier, provider, and channel also move together in this set, which is another good reason to show the work plainly. Getting reps in, keeping it honest, keeping it useful.
