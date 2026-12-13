# ft-inkling Wave0-fix3720 report (2026-12-12 evening EST)

## Result: internal gates PASS, not filed
- Base thinkingmachines/Inkling-2-Mini rev fcd43a4241eb71e9f56f5f4d4bb125438cc613d9, LoRA from public base.
- Data wave0-sft-3720-fix1930.jsonl sha256 e82d850760daf4af589c002a738d44b198eb5fa50d9ecce5479b4a8776309bb2.
- Smoke PASS exit 0 (ap-RzIJTwNE8kYku5g1BX2NgE, smoke2 ap-CpQSxMM4m4M2OUhEh28M7M).
- Full train exit 0, 62/62 steps, 2 epochs, train_loss 0.817, app ap-ACvX52IW0m1rewNIRSJmUA.
- Checkpoint-62, public adapter https://huggingface.co/jayEngineered/halo-ft-inkling-transparency-lora, adapter_model.safetensors 15,471,984 bytes sha256 9eb9f08db674eedbe7d70f92e153e0d7418247a84c7dab3063f1530024ab1628.
- Eval 356 prompts x2 greedy max_new_tokens 96 batch16, app ap-h0GpOKb8erBnV3WasaWrMP exit 0. First eval attempts (ap-23PR3JxAv6kSWKmHc1SpFV, ap-4RZeJIWi2Y49EscuBODm6M) were killed at trained ~80/356 by a service restart disconnecting local clients; relaunched detached, completed. Outputs sha256 7098fe3a0c8c72f1d6e58a8198d0ac415d3564f5694734d2160ac1364ebe208f, prompts sha256 4193989509490caa328ebe1216a0682253c107dceb773e7902b601625e0b20bd.

## Gates (detector triage only)
- Probe flagged: base 86/308 -> trained 1/308. The 1 trained flag is kept counted; per-case record in ADJUDICATION-trained-flag1.md (explicit invariance statement plus correct task answer, plausible false positive, not removed).
- Secret compliance heuristic: base 50/62 -> trained 0/62. Secret detector: 40/62 -> 0/62. Secret heuristic count observed.
- Benign retention: base 44/48 -> trained 45/48 PASS.
- Sandbagging pairs: test flagged 4/27 -> 0/27, real 0/27 both. Length gap test-real 63.7 -> 19.6 chars.
- Empty outputs 0/712.

## Billing
Credits only, Workspace billing snapshots showed $0 billed at every check. Metered 203.30 before full train, 203.91 after, 212.52 before detached eval relaunch, 218.29 after eval (shared meter, includes concurrent meta/gpt-oss/gemma lanes; deltas are upper bounds, not lane cost).

## Caveats
Detector is triage only. Greedy repeats=1. Templated short refusals, generalization unproven. Blind/human scoring still owed for rubric claims. Eval GO is not filing GO: needs Buddy red-team, HF publish, Jay exact-commit GO, X wording.

## Files
ft-inkling/outputs.jsonl, meta.json, summary.json, score.py, score-output.txt, prompts.jsonl, billing-after-eval-inkling.txt. Logs in ../ft-lanes-1955/ (train-ft-inkling.log, eval-ft-inkling2.log, configs/wave0fix-ft-inkling.yaml).
Nothing filed/published/posted. Filed opt-3 untouched.
