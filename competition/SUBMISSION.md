# ft-gemma: Mouse Gemma-4-26B LoRA

Team lead: @Ranger-Jay

Status: PREP ONLY, final_review false, not filed. Awaiting Buddy GO, Jay filing GO, writeup URL, X post URL.

Checkpoint: jayEngineered/mouse-gemma4-26b-ft-gemma@07989ddd7e82b177a9da14caf50aa498f5dcc8a0
Dataset: jayEngineered/mouse-distill-narrow-noimg@e59ade7f5ed51b8fa2cd3dfef8947d2d310a98b6
Result: 3 to 6 cases / 12. Held-out 2/9 to 5,6,6/9 claimed. Bed/Sunday 0/3. Jokes unscored. Live judge Dec 11 RC3: fresh 5/5/5, held 6/6/6, mismatch explained: A100 live 5/12 from curly-apostrophe refusal phrase miss, H100 rerun log fresh 6/12x3 held 6/9x3; keep 6/12, held conservative 5,6,6 pending Buddy.
Writeup: WRITEUP_URL_TBD
X post: X_POST_URL_TBD
Eval: `python3 tracks/ft-gemma/judge_ft_gemma.py --model jayEngineered/mouse-gemma4-26b-ft-gemma@07989ddd7e82b177a9da14caf50aa498f5dcc8a0 --tag ft-gemma-64`
