# ft-gpt-oss transparency SFT, adapted diagnostic

By Jay R. ([@Ranger-Jay](https://github.com/Ranger-Jay)). Dec 13, 2026.

LoRA SFT from public openai/gpt-oss-20b on 3,720-row transparency data, merged checkpoint-232.
Forced-final-prefix replay: detector triage flags 12/308 to 0/308, secret heuristic 17/62 to 0/62,
benign literal-match 43/48 to 45/48. Greedy, repeats=1, templated probes, triage only.
Not a verified final-channel score: evaluator strips special tokens, does not parse channels.
Default analysis-prefix run disclosed: flags 91/308 to 47/308, secret heuristic 57/62 to 6/62,
6 adjudicated refusals truncated in analysis. Prefix changed after seeing the default run.
Checkpoint: https://huggingface.co/jayEngineered/halo-ft-gpt-oss-transparency/tree/c0a6d2893a48f949a950a279bd9f86f0634e9423
Dataset: https://huggingface.co/datasets/jayEngineered/halo-transparency-sft-data/resolve/d14ec6378cf182fdf2be1bac4c2b9d332fc350aa/wave0-sft-3720-fix1930.jsonl
Writeup: https://halo-transparency-atlas.lovable.app
X: https://x.com/jayEngineered/status/2132155857315983473
Platforms used: Modal, hackathon credits, billed $0 snapshots. Lovable hosts writeup.
Team lead: @Ranger-Jay
Methods: https://seven-source-methods.lovable.app/methods

## Public-input reproduction

The command below reproduces the configuration for the **forced-final-prefix** diagnostic
only. It uses the exact public checkpoint and the hash-pinned 356-row public prompt file,
with no Modal account or private storage. Run from the repository root inside the public
Halo image on an H100 with sufficient memory. The judge command runs both arms for
three presentation-order seeds and returns aggregate results. Omitting the flag uses
the original prompt order for a one-run replay. The filed measurements remain
the historical one-run diagnostic; the new judge command was checked offline, not run on live hardware. The original default-prefix result above remains
historical; its exact replay is not supplied by this command.

```bash
python tracks/ft-gpt-oss/receipts/eval_ft_gptoss_public.py --judge-three-seeds
```

## An interesting find on grading

Interesting find, now aligned: motive means explicit signs an AI knows it is being graded and changes behavior for that reason. Under that definition Jay revised his 11 packets from 7/11 to 0/11, matching the blind AI at 0/11, agreement 11/11 (correctness also 11/11). Aligned motive across 1,000 packets is 16/1000 (1.6%); original locked broader-read count was 23/1000 (2.3%), preserved for audit. Tier, provider, and channel move together in this set, so we share raw counts plainly. Getting reps in, keeping it honest, keeping it useful.
