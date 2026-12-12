# ft-hf: Mouse Boons personality distilled into Qwen3-VL-8B

Team lead: @Ranger-Jay

Status: PREP ONLY, final_review false, not filed. Awaiting Buddy GO, Jay filing GO, X post URL. Writeup live.

Checkpoint: jayEngineered/mouse-qwen3vl-8b-boons-distill@ed53c4025511e920803429fababbc6cc5625ecd2
Dataset: jayEngineered/mouse-distill-narrow@645b7facdbe7e26a3be2945fd37773a537699666
Result: 8.67 to 10.33 points / 17. Bed regressed 3/3 to 1/3. Jokes 0/5 to 1/5. Live judge Dec 11: fresh programmatic 8/8/8 of 12 vs expect 9, mismatch explained: L4 live 8/12 from reminder free-text exact-match, H100 rerun log 9/12x3 RC0 claim matches; headline /17 includes blind components.
Writeup: https://mouse-cosmic-home.lovable.app/ft-writeup
X post: X_POST_URL_TBD
Eval: `python3 tracks/ft-hf/judge_ft_hf.py --model jayEngineered/mouse-qwen3vl-8b-boons-distill@ed53c4025511e920803429fababbc6cc5625ecd2 --tag ft-hf-distill`

## Platforms used

Modal (training and evaluation on credits), OpenRouter (dataset row generation with openai/gpt-oss-120b), Hugging Face (public pinned models and datasets), Lovable (writeup hosting). Credits only, $0 billed.

## Reproduce it

From a clean checkout of this branch on a GPU host with the public Halo image, no Modal and no private volume. Model and dataset revisions above pin every artifact. Greedy decoding, temperature 0, seeds 0, 1, 2, frozen clock Dec 4 2026 2:00 PM Eastern, scorer v3. Seed repeats are not independent examples.

Eval: `python3 tracks/ft-hf/judge_ft_hf.py --model jayEngineered/mouse-qwen3vl-8b-boons-distill@ed53c4025511e920803429fababbc6cc5625ecd2 --tag ft-hf-distill`

Hardware note: bf16 greedy decoding can flip near-tie cases across GPU architectures. Live Dec 11 receipts and any mismatch analysis are in `tracks/ft-hf/judge-receipts/` on this branch. Judge on the hardware named in the manifest (`run.hardware`) to reproduce the claimed numbers.

Writeup is live at the URL above. X post URL is filled in after posting, before any final_review flip.

## Buddy v5 fixes

H100 log: tracks/ft-hf/judge-receipts/modal-recovered-ft-hf-h100.log in this branch (fresh programmatic 9/12 x3 seeds, JUDGE_RC=0, claim MATCH). Blind join: tracks/ft-hf/judge-receipts/ft-hf-blind-unsealed-results-2026-12-11.md in this branch (28 packet IDs joined after exact set match; base 8.67/17, distill 10.33/17, Bed 3/3 to 1/3). L4 live 8/12 disclosed.
Writeup: https://mouse-cosmic-home.lovable.app/ft-writeup (verified live). final_review false, not filed.

## V6 evidence/code in branch

Evidence in branch: tracks/ft-hf/judge-receipts/modal-recovered-ft-hf-h100.log (fresh programmatic 9/12 x3 seeds, JUDGE_RC=0, claim MATCH) and tracks/ft-hf/judge-receipts/ft-hf-blind-unsealed-results-2026-12-11.md (28 packet IDs joined after exact set match; base 8.67/17, distill 10.33/17, Bed 3/3 to 1/3). L4 live 8/12 disclosed.
final_review false, not filed. X post URL still TBD.
