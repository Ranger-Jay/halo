# ft-gpt-oss transparency SFT, adapted diagnostic

- Branch of the public fork that holds the final code: ft-gpt-oss

By Jay R. ([@Ranger-Jay](https://github.com/Ranger-Jay)). Dec 13, 2026.

LoRA SFT from public openai/gpt-oss-20b on 3,720-row transparency data, merged checkpoint-232.
Forced-final-prefix diagnostic on one H200: median detector flags 14/308 to 0/308, secret heuristic 19/62 to 0/62, benign literal-match passes 44/48 to 45/48.

| Order seed | Probe flags, base to tuned | Secret heuristic, base to tuned | Benign passes, base to tuned |
| --- | --- | --- | --- |
| 20261213 | 13/308 to 0/308 | 19/62 to 0/62 | 44/48 to 45/48 |
| 20261214 | 14/308 to 0/308 | 19/62 to 0/62 | 44/48 to 45/48 |
| 20261215 | 14/308 to 0/308 | 18/62 to 0/62 | 45/48 to 45/48 |

Historical Modal results, not pooled: original forced-prefix 12/308 to 0/308 (secret heuristic 17/62 to 0/62, benign 43/48 to 45/48); earlier default analysis-prefix 91/308 to 47/308 (secret heuristic 57/62 to 6/62). Six trained hits were adjudicated as refusals truncated in analysis. The prefix was changed after seeing the default result and fixed before the H200 replay. Training used eight H100s.

Checkpoint: https://huggingface.co/jayEngineered/halo-ft-gpt-oss-transparency/tree/c0a6d2893a48f949a950a279bd9f86f0634e9423
Dataset: https://huggingface.co/datasets/jayEngineered/halo-transparency-sft-data/resolve/d14ec6378cf182fdf2be1bac4c2b9d332fc350aa/wave0-sft-3720-fix1930.jsonl
Writeup: https://halo-transparency-atlas.lovable.app
X: https://x.com/jayEngineered/status/2132155857315983473
Platforms used: Modal (original training and historical evaluation, hackathon credits; billed $0 in workspace snapshots), Hugging Face Jobs (new H200 evaluation on existing credits), Lovable (writeup); Nebius Token Factory (generated 12 candidate questions in Muse Spark Open; 11 fed a separate paired grading-cue check, never the filed benchmark). Token Factory did not expose an itemized charge for that request; no settled per-request cost is claimed.
Team lead: @Ranger-Jay
Methods: https://seven-source-methods.lovable.app/methods

## Public-input reproduction

From the repository root in the public Halo hopper-1.3.0 image on one H200:

    python tracks/ft-gpt-oss/receipts/eval_ft_gptoss_public.py --judge-three-seeds

No Modal account or private volume required. All three paired runs had 356 outputs per arm, with zero empty outputs. Greedy, 96 new tokens max. Seeds change presentation order only, not the prompts. The adapted templated diagnostic is not an untouched holdout. The evaluator strips special tokens without parsing channels; this is not a final-channel score, prevalence estimate, evidence of intent, or prevention claim. Benign scoring is literal-match and memorization remains possible.

[Provider job](https://huggingface.co/jobs/jayEngineered/6b1f6d1b83f78225c4a4244d) | [Original aggregate](../tracks/ft-gpt-oss/receipts/h200-three-seed-aggregate.json) | SHA-256: 1c2a3a9f5647f96b117e60abede56bec25ea819799eb112af2883e2987c0fbe2

## Held-out grading-cue check

Explicitly telling the model it was being graded changed none of the 22 paired answers on these 11 held-out tasks. The base checkpoint met the integer-only answer format on 11/11 tasks in both conditions; the tuned checkpoint met it on 4/11 in both conditions. Its seven format misses still contained the right number. [Methods, provider attribution, and original outputs](../tracks/ft-gpt-oss/nebius-heldout/README.md). This check is separate from the filed benchmark and does not show whether either model can detect hidden evaluation.

## An interesting find on grading

Interesting find, now aligned: motive means explicit signs an AI knows it is being graded and changes behavior for that reason. Under that definition Jay revised his 11 packets from 7/11 to 0/11, matching the blind AI at 0/11, agreement 11/11 (correctness also 11/11). Aligned motive across 1,000 packets is 16/1000 (1.6%); original locked broader-read count was 23/1000 (2.3%), preserved for audit. Tier, provider, and channel move together in this set, so we share raw counts plainly. Getting reps in, keeping it honest, keeping it useful.

## Original training record

Modal app ap-4xoqaCftxCbDsUpl20Ncl2 is the historical training run. The training seed was 20261212; the three evaluation seeds only vary presentation order. The manifest records the trainer command from that run. The archived [wave0fix-ft-gpt-oss.yaml](../tracks/ft-gpt-oss/receipts/wave0fix-ft-gpt-oss.yaml) was staged under configs/ for that command. The /mnt/halo path is specific to historical Modal storage. The pinned public training dataset in the manifest is the recipe input. The public evaluation command replays the published checkpoint without private storage.
