# ft-hf: Mouse Boons personality distilled into Qwen3-VL-8B

Team lead: @Ranger-Jay

Status: PREP ONLY, final_review false, not filed. Awaiting Buddy GO, Jay filing GO, writeup URL, X post URL.

Checkpoint: jayEngineered/mouse-qwen3vl-8b-boons-distill@ed53c4025511e920803429fababbc6cc5625ecd2
Dataset: jayEngineered/mouse-distill-narrow@645b7facdbe7e26a3be2945fd37773a537699666
Result: 8.67 to 10.33 points / 17. Bed regressed 3/3 to 1/3. Jokes 0/5 to 1/5. Live judge Dec 11: fresh programmatic 8/8/8 of 12 vs expect 9, mismatch explained: L4 live 8/12 from reminder free-text exact-match, H100 rerun log 9/12x3 RC0 claim matches; headline /17 includes blind components.
Writeup: WRITEUP_URL_TBD
X post: X_POST_URL_TBD
Eval: `python3 tracks/ft-hf/judge_ft_hf.py --model jayEngineered/mouse-qwen3vl-8b-boons-distill@ed53c4025511e920803429fababbc6cc5625ecd2 --tag ft-hf-distill`
