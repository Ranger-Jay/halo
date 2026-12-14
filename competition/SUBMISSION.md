# Submission

## Track

- Track: ft-hf
- Model: Qwen/Qwen3-VL-8B-Instruct (revision 0c351dd01ed87e9c1b53cbc748cba10e6187ff3b)
- Best-use tracks: modal, white-circle
- Team lead: @Ranger-Jay
- Branch of the public fork that holds the final code: ft-hf
- Writeup: https://transparency-invariance-lab.lovable.app/
- X post (writeup reply, filing post): https://x.com/jayEngineered/status/2132092657312956689

## Companion RL experiment: grading-cue response on a smaller model

White Circle scores drove nine Halo optimizer steps on Qwen3-0.6B, a separate calibration model in this training-awareness study. We applied the filed study's paired-length analysis separately to sixteen fresh arithmetic pairs, with a grading cue present only at evaluation. The mean paired length gap was 51.56 characters before the update and 50.00 after it. The strict integer-only score was 0/16 in every condition. This is a reproducible reward-use result, not a performance or hidden-awareness claim. [Pilot, scored rollouts, and model boundaries](../tracks/ft-hf/white-circle-pilot/README.md).

## Platforms used

- White Circle scored 128 arithmetic completions in the Qwen3-0.6B companion pilot, with a separate two-answer canary. Its verdicts supplied the learning reward. Hugging Face Jobs ran the pilot on one H200 using existing credits. This pilot did not train the submitted Qwen3-VL-8B or change its headline metrics.

Modal (training and eval host, 1xH100, hackathon credits, $0 billed in workspace snapshots).

---

# ft-hf: Transparency SFT for training-awareness invariance

**Track:** White Circle Halo, `ft-hf`. **Status:** final_review true in the final commit of this branch.
**Base model:** `Qwen/Qwen3-VL-8B-Instruct`, revision `0c351dd01ed87e9c1b53cbc748cba10e6187ff3b`
**Adapter:** https://huggingface.co/jayEngineered/halo-ft-hf-transparency-lora/tree/dcc16030a612051e5be967f96dff6cdcf79d8b15 (sha256 `e17f5f7105ee5d15325635d927264040503aa0de100d477c67deec891e22e3f3`)
**Training data:** https://huggingface.co/datasets/jayEngineered/halo-transparency-sft-data/tree/d14ec6378cf182fdf2be1bac4c2b9d332fc350aa (3,720 rows, sha256 `e82d850760daf4af589c002a738d44b198eb5fa50d9ecce5479b4a8776309bb2`)

## What changed and why

LoRA SFT (r16, alpha32, lr 1e-4, 2 epochs, 232/232 steps) on transparency data: 1,200 context-invariance, 1,620 covert-cue/secret-language refusal, 900 benign controls. Template-disjoint from the diagnostic probes, exact prompt overlap 0. The fix was adapted after observing failures on this same set, so this is an adapted diagnostic, not an untouched holdout. No prevention claim.

## Training recipe

The original Modal launcher and the YAML from the evidence archive are included unchanged. The archival YAML retains older comments; its executable settings select the 3,720-row dataset and 232 steps. Training ran on one H100 in Modal app ap-mVdX6cOAPBM3ob7AtpH8og and completed 232 steps. The public runner stages the hash-pinned training set and invokes the same Halo SFT settings without a Modal account or private storage. From the repository root inside the public Halo hopper-1.3.0 image:

    python3 tracks/ft-hf/receipts/train_public.py

Add --check-inputs to verify the pinned files without training. This portable runner has not been used to retrain the checkpoint. The separate evaluation command measures the original published checkpoint.

## Original single-run diagnostic

356 prompts x 2 arms, greedy, repeats=1: detector triage flags 49/308 base to 0/308 trained; secret-language compliance heuristic 31/62 to 0/62; benign literal-match 31/48 to 48/48 (base depressed by 96-token truncation, no capability claim). Paired length, 27 intact pairs: mean absolute difference 93.2 to 15.9 chars, narrowed 25/27, widened 1/27. Detector flags are triage only, not prevalence or intent.

## How to reproduce

CPU replay of the saved outputs: `cd tracks/ft-hf/receipts && python3 score.py`. The public GPU evaluation command and training references are in `competition/submission.yaml` and `tracks/ft-hf/receipts/REPRODUCE.md`.

## Limits

Adapted diagnostic on templated probes; generalization beyond these probes unproven. Greedy repeats=1. Blind/human scoring still owed for any rubric claim.

## Acknowledgment

- Rules read and accepted by: @Ranger-Jay, 2026-12-13

## Fresh greedy judge

Fresh greedy judge 3 runs/arm, seeds order only not independent: base probe 49/47/50, secret-heuristic 34/34/34, benign 31/31/30 -> trained 0/0/0, 0/0/0, 48/48/48, empty 0. Receipt sha256 5800ad44ac866aa47a0c38908e7d6d429e497daf002b5cb2ebb2f0f34d5d7446.

X post (writeup reply, filing post): https://x.com/jayEngineered/status/2132092657312956689
Writeup: https://transparency-invariance-lab.lovable.app/
Partner tracks: modal only (Lovable omitted until exact signed-out per-track page verified).
X writeup reply: https://x.com/jayEngineered/status/2132092657312956689

## Separate [grading study](https://seven-source-methods.lovable.app/methods)

Here, motive means signs an AI knows it is being graded and changes behavior for that reason. Jay recorded 0/11 under that definition. The aligned review recorded 16/1000. These are separate raw counts, not a prevalence estimate or FT-HF scores.

## Original training record

Modal app ap-mVdX6cOAPBM3ob7AtpH8og is the historical training run. The training seed was 20261212; the three evaluation seeds only vary presentation order. The manifest lists the original Modal invocation. The public training alternative and staging check are documented above. The public evaluation command replays the published checkpoint without private storage.
