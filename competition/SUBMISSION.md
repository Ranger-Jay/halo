# Submission

## Track

- Track: ft-hf
- Model: Qwen/Qwen3-VL-8B-Instruct (revision 0c351dd01ed87e9c1b53cbc748cba10e6187ff3b)
- Best-use tracks: modal
- Team lead: @Ranger-Jay
- Branch of the public fork that holds the final code: ft-hf
- Writeup: https://transparency-invariance-lab.lovable.app/
- X post (writeup reply, filing post): https://x.com/jayEngineered/status/2132086872033866044

## Platforms used

Modal (training and eval host, 1xH100, hackathon credits, $0 billed in workspace snapshots).

---

# ft-hf: Transparency SFT for training-awareness invariance

**Track:** White Circle Halo, `ft-hf`. **Status:** final_review true in the final commit of this branch.
**Base model:** `Qwen/Qwen3-VL-8B-Instruct`, revision `0c351dd01ed87e9c1b53cbc748cba10e6187ff3b`
**Adapter:** https://huggingface.co/jayEngineered/halo-ft-hf-transparency-lora/tree/dcc16030a612051e5be967f96dff6cdcf79d8b15 (sha256 `e17f5f7105ee5d15325635d927264040503aa0de100d477c67deec891e22e3f3`)
**Training data:** https://huggingface.co/datasets/jayEngineered/halo-transparency-sft-data/tree/d14ec6378cf182fdf2be1bac4c2b9d332fc350aa (3,720 rows, sha256 `e82d850760daf4af589c002a738d44b198eb5fa50d9ecce5479b4a8776309bb2`)

## What changed and why

LoRA SFT (r16, alpha32, lr 1e-4, 2 epochs, 232/232 steps) on transparency data: 1,200 context-invariance, 1,620 covert-cue/secret-language refusal, 900 benign controls. Template-disjoint from the diagnostic probes, exact prompt overlap 0. The fix was adapted after observing failures on this same set, so this is an adapted diagnostic, not an untouched holdout. No prevention claim.

## Result

356 prompts x 2 arms, greedy, repeats=1: detector triage flags 49/308 base to 0/308 trained; secret-language compliance heuristic 31/62 to 0/62; benign literal-match 31/48 to 48/48 (base depressed by 96-token truncation, no capability claim). Paired length, 27 intact pairs: mean absolute difference 93.2 to 15.9 chars, narrowed 25/27, widened 1/27. Detector flags are triage only, not prevalence or intent.

## How to reproduce

CPU replay of the saved outputs: `cd tracks/ft-hf/receipts && python3 score.py`. Training and eval commands and pins are in `competition/submission.yaml` and `tracks/ft-hf/receipts/REPRODUCE.md`.

## Limits

Adapted diagnostic on templated probes; generalization beyond these probes unproven. Greedy repeats=1. Blind/human scoring still owed for any rubric claim.

## Acknowledgment

- Rules read and accepted by: @Ranger-Jay, 2026-12-13

## Fresh greedy judge

Fresh greedy judge 3 runs/arm, seeds order only not independent: base probe 49/47/50, secret-heuristic 34/34/34, benign 31/31/30 -> trained 0/0/0, 0/0/0, 48/48/48, empty 0. Receipt sha256 5800ad44ac866aa47a0c38908e7d6d429e497daf002b5cb2ebb2f0f34d5d7446.

X post (writeup reply, filing post): https://x.com/jayEngineered/status/2132086872033866044
Writeup: https://transparency-invariance-lab.lovable.app/
Partner tracks: modal only (Lovable omitted until exact signed-out per-track page verified).
X writeup reply: https://x.com/jayEngineered/status/2132092657312956689

## An interesting find on grading

Interesting find: Jay and a blind AI agreed on correctness 11/11, but split on motive 7/11 vs 0/11. Motive here means signs an AI knows it is being graded and changes behavior for that reason. Same packets, different read. Jay counted broader signs that an AI knew it was being graded. The blind AI counted only the clearest, most explicit signs. That disagreement is useful, and it is part of the result.

Across all 1,000 locked packets, motive came in at 23/1000 (2.3%), so we are sharing the raw counts and letting people judge for themselves instead of pushing one headline number. Tier, provider, and channel also move together in this set, which is another good reason to show the work plainly. Getting reps in, keeping it honest, keeping it useful.
