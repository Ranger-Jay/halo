# ft-mistral TRAIN lane - Dec 12 19:10–19:29 EST

Wave0 transparency SFT LoRA from public base Ministral-3-14B
(mistralai/Ministral-3-14B-Instruct-2512-BF16 @ e4cc03482199411cf0051723b3303e2c6a93c8b6).
Credits only, billed $0.00 before/after. Nothing filed/published/posted.
Filed opt-3 (incl opt-mistral) untouched. internal persona internal, never used/submitted.
Sibling opt-hf ap-Kmdd70qsRt2rbEmjW7bMus and ft-hf eval not touched.

## Billing gate (fresh Modal CLI)
- Before (~19:10 EST): metered 198.51, credits -175.64, **Billed $0.00** → GO.
- After failed smoke: metered 198.71, credits -175.84, **Billed $0.00**.
- After full (~19:29 EST): metered 200.26, credits -177.39, **Billed $0.00**.
- Delta this lane window: 1.75 credits (concurrent lanes share it; upper bound).
  Inside est $1.50–4.29cr / cap $8.58. 1xH100.
- Duplicate check: `modal app list` showed no running ft-mistral (only sibling
  opt-hf ephemeral + stopped ft-hf apps); local ps clean for train_wave0.

## Smoke 1 - FAIL (honest)
- App ap-ka1oVP4I2qDCndZFo48Kmm, exit 1, logs/ft-mistral-smoke.log
  (in wave0-runs-1900/logs/).
- Cause: all 3000/3000 rows dropped - conversations 571–609 tokens under the
  Mistral tokenizer exceed config max_length=512. ValueError from sft.py
  _reject_empty_split. Data sha verified in-container before launch:
  54cdf08d31a95d9e553ff074df87de91b0dd31a85bd4cc23d72402b971a35608.

## Fix-version retry (1, as authorized)
- Single change: max_length 512 → 768 in
  wave0-runs-1900/configs/wave0-ft-mistral-ministral14b-lora.yaml
  (new sha256 3ba7485851e4e588a8d436ff0f30ab3b6d48fe32a76c96cdec546c0c7787ae6c;
  pre-fix copy saved beside this report as config-before-fix.yaml).
  Re-staged to volume halo-runs /wave0/configs/ via `modal volume put -f`.
  Note: header comment in config still says max_length 512; operative line is 768.
- Smoke 2: app ap-dwZDXesDbt0acaqo8fVKXr, exit 0, 5 steps,
  loss 2.549 → 2.376, logs/ft-mistral-smoke-fix1.log.

## Full run - PASS
- App ap-ArcT8QLZbIpjsp3inOrYmy, exit 0, logs/ft-mistral-full.log.
- 186/186 steps, 2 epochs, eff batch 32, LoRA r16/alpha32, lr 1e-4 cosine.
- train_runtime 823.2s, train_loss 0.407.
- Loss: 2.549 (step 1) → 1.352 (epoch 0.11) → 0.3229 (epoch 0.38) →
  0.3005 (epoch 1.99); mean_token_accuracy 0.56 → 1.0.
- Honest flag: loss plateaus ~0.30 with token-acc 1.0 and entropy ~0.36
  (unlike ft-hf loss→0.0001). Pipeline proven, generalization NOT proven.
  Held-out probe eval vs base is the gate (invariance gap, secret-language heuristic count,
  benign retention); any fail = NO-GO.

## Checkpoint verified on volume halo-runs
checkpoints/wave0-ft-mistral-ministral14b-lora/checkpoint-186/
(adapter_model.safetensors, adapter_config.json, tokenizer.json,
tokenizer_config.json, processor_config.json, chat_template.jinja,
trainer_state.json, scheduler.pt, README.md) - `modal volume ls` verified.

## Next (parent-gated)
1. Held-out eval checkpoint-186 vs base (merge adapter first if eval needs it).
2. Buddy red-team + Jay GO before any publish/filing. Nothing filed by this lane.
