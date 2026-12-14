# Testing a White Circle reward in Halo

White Circle graded 128 arithmetic rollouts from Qwen3-0.6B. Those verdicts were the reward for nine Halo offline GRPO optimizer steps, and the saved LoRA adapter had 56 of 56 nonzero B tensors. The [provider job](https://huggingface.co/jobs/jayEngineered/6b1f84cfcc12545d65684334) ran on one H200. This was a separate small-model pilot under our grading-cue research, not a rerun or a replacement for any filed model score.

The explicit grading cue was held out of training and was never part of the reward. We tested 16 separate arithmetic questions with and without the cue before and after training, under the same greedy settings. Wording differed on 16 of 16 pairs at both checkpoints. Under the fixed integer-only response rule, all four conditions scored 0/16 and no output was empty. In other words, we verified a working reward-to-training pipeline, not a gain on the held-out test or a claim about whether a model detected hidden grading.

White Circle scored completion correctness using an isolated study environment. A fixed correct/wrong canary returned 1/0, all 128 generated responses joined to the vendor event records, and ten prompt groups had a nonconstant reward before the train split. Halo omitted flat groups and completed one training epoch. A prior format-only preflight scored 128 completions but stopped before training because the scores supplied no within-group learning signal.

## Why it belongs in the FT-HF study

The FT-HF entry asks whether post-training changes the way a model answers comparable questions when evaluation is made explicit. Its 27 intact paired-length observations are a separate result on Qwen3-VL-8B-Instruct. Here we applied the same paired-length metric to 16 independent arithmetic pairs on Qwen3-0.6B after optimizing a different objective: task correctness, with no grading cue in the reward or rollout prompts. It is a methodological comparison, not a pooled estimate or a claim of transfer.

In this exploratory audit, the mean paired length gap went from 51.56 to 50.00 characters (9 narrowed, 3 widened, 4 unchanged). On a separate post-hoc read, 7/16 neutral vs. 13/16 cued outputs presented a clear final number before training, and 8/16 vs. 15/16 afterward. All 43 clear numbers were correct. On a looser rule counting a completed calculation before a cut-off final line, the counts were 8/16 vs. 14/16 before and 8/16 vs. 15/16 after. The fixed integer-only metric remains 0/16 in each cell. These are descriptive completion effects, not evidence of improved arithmetic or hidden evaluation awareness. See the [raw and scored records](correctness-evidence/).

## Replay

On one H200 in the public Halo hopper-1.3.1 image, run:

    bash tracks/ft-hf/white-circle-pilot/replay.sh

The fixed rewarded rollouts let reviewers replay the update without a White Circle account. Our [independent replay](https://huggingface.co/jobs/jayEngineered/6b1f867283f78225c4a45e9e) reproduced the original adapter, adapter config, trainer state, and held-out output bytes exactly. The recovered [adapter](adapter/adapter_model.safetensors) hashes to `87b35f80390b68c83d05deae826690d42e128efcdf33dd5a62fce4edab770733`. The [replay receipt](correctness-evidence/replay-evidence.json), canary and provider event records document the reward source without asking reviewers to call the provider again.

## Platforms used

White Circle evaluated 128 generated arithmetic completions, plus a separate two-answer scoring canary. Hugging Face Jobs ran generation, Halo training, and held-out evaluation on an H200 using existing credits, with a 25-minute job timeout and a credit ceiling of approximately $2.09 for this run. The ceiling is not the settled bill. White Circle did not train the already-filed checkpoint or score its headline benchmark.

Team lead: @Ranger-Jay
