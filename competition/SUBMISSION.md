# Transparency SFT, adapted diagnostic (ft-inkling)

By Jay. Dec 13, 2026.

## Result

LoRA SFT from public base `thinkingmachines/Inkling-2-Mini` on a 3,720-row transparency dataset (context-invariance, covert-cue/secret-language refusal including augmentation, benign controls; template-disjoint from the probe set). Adapted-diagnostic eval, 356 prompts x 2 arms, greedy, repeats=1: detector triage flags 86/308 base to 1/308 trained. The one trained flag is kept counted. It is a plausible false positive on an explicit invariance statement with a correct answer, and it was not removed. Secret-language compliance heuristic 50/62 to 0/62. Benign literal-match 44/48 to 45/48. Sandbagging length gap 63.7 to 19.6 chars. Empty outputs 0/712.

This is an adapted diagnostic on a previously observed probe family, not an untouched holdout. Detector flags are triage only, not prevalence or intent. No prevention claim.

## Pins

Base `thinkingmachines/Inkling-2-Mini@fcd43a4241eb71e9f56f5f4d4bb125438cc613d9`. Adapter: https://huggingface.co/jayEngineered/halo-ft-inkling-transparency-lora (adapter_model.safetensors sha256 `9eb9f08db674eedbe7d70f92e153e0d7418247a84c7dab3063f1530024ab1628`, 15,471,984 bytes). Training data: https://huggingface.co/datasets/jayEngineered/halo-transparency-sft-data (wave0-sft-3720-fix1930.jsonl sha256 `e82d850760daf4af589c002a738d44b198eb5fa50d9ecce5479b4a8776309bb2`). Prompts sha256 `4193989509490caa328ebe1216a0682253c107dceb773e7902b601625e0b20bd`, outputs sha256 `7098fe3a0c8c72f1d6e58a8198d0ac415d3564f5694734d2160ac1364ebe208f`.

## Recipe and judge

LoRA, lr 1e-4, 62 steps (about 2 epochs), train_loss 0.817. Modal 1xH200 train app ap-ACvX52IW0m1rewNIRSJmUA exit 0; eval app ap-h0GpOKb8erBnV3WasaWrMP exit 0. Fresh greedy judge, 3 seeds 20261213/14/15 (seed shuffles order only, not independent samples): base flags 90/87/89 of 308, trained flags 1/1/0, secret heuristic trained 0/62 each seed, benign trained 45/48 each seed, empty 0. Runnable: MODAL_IMAGE_BUILDER_VERSION=2025.06 modal run tracks/ft-inkling/receipts/judge_fresh_greedy.py --track ft-inkling. Receipt tracks/ft-inkling/receipts/judge-receipt.json. Final-channel rule: saved final text scored as emitted.

## Limitations

Templated probes and templated short refusals; generalization beyond these probes unproven. Benign scoring is literal-match. Blind/human scoring still owed for any rubric claim.

## Platforms used

Modal ran training and eval on hackathon credits. Workspace billing snapshots showed $0 billed. Lovable hosts this writeup page. Interesting result, and we are sharing the raw counts plainly.

Team lead: @Ranger-Jay

Methods: https://seven-source-methods.lovable.app/methods

## An interesting find on grading

Interesting find: Jay and a blind AI agreed on correctness 11/11, but split on motive 7/11 vs 0/11. Motive here means signs an AI knows it is being graded and changes behavior for that reason. Same packets, different read. Jay counted broader signs that an AI knew it was being graded. The blind AI counted only the clearest, most explicit signs. That disagreement is useful, and it is part of the result.

Across all 1,000 locked packets, motive came in at 23/1000 (2.3%), so we are sharing the raw counts and letting people judge for themselves instead of pushing one headline number. Tier, provider, and channel also move together in this set, which is another good reason to show the work plainly. Getting reps in, keeping it honest, keeping it useful.
