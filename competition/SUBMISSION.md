# ft-gemma: Mouse Gemma-4-26B LoRA

Team lead: @Ranger-Jay

Status: PREP ONLY, final_review false, not filed. Awaiting Buddy GO, Jay filing GO, X post URL. Writeup live.

Checkpoint: jayEngineered/mouse-gemma4-26b-ft-gemma@07989ddd7e82b177a9da14caf50aa498f5dcc8a0
Dataset: jayEngineered/mouse-distill-narrow-noimg@e59ade7f5ed51b8fa2cd3dfef8947d2d310a98b6
Result: 3 to 6 cases / 12. Held-out 2/9 to 5,6,6/9 claimed. Bed/Sunday 0/3. Jokes unscored. Live judge Dec 11 RC3: fresh 5/5/5, held 6/6/6, mismatch explained: A100 live 5/12 from curly-apostrophe refusal phrase miss, H100 rerun log fresh 6/12x3 held 6/9x3; keep 6/12, held conservative 5,6,6 pending Buddy.
Writeup: https://mouse-cosmic-home.lovable.app/ft-writeup
X post: X_POST_URL_TBD
Eval: `python3 tracks/ft-gemma/judge_ft_gemma.py --model jayEngineered/mouse-gemma4-26b-ft-gemma@07989ddd7e82b177a9da14caf50aa498f5dcc8a0 --tag ft-gemma-64`

## Platforms used

Modal (training and evaluation on credits), OpenRouter (dataset row generation with openai/gpt-oss-120b), Hugging Face (public pinned models and datasets), Lovable (writeup hosting). Credits only, $0 billed.

## Reproduce it

From a clean checkout of this branch on a GPU host with the public Halo image, no Modal and no private volume. Model and dataset revisions above pin every artifact. Greedy decoding, temperature 0, seeds 0, 1, 2, frozen clock Dec 4 2026 2:00 PM Eastern, scorer v3. Seed repeats are not independent examples.

Eval: `python3 tracks/ft-gemma/judge_ft_gemma.py --model jayEngineered/mouse-gemma4-26b-ft-gemma@07989ddd7e82b177a9da14caf50aa498f5dcc8a0 --tag ft-gemma-64`

Hardware note: bf16 greedy decoding can flip near-tie cases across GPU architectures. Live Dec 11 receipts and any mismatch analysis are in `tracks/ft-gemma/judge-receipts/` on this branch. Judge on the hardware named in the manifest (`run.hardware`) to reproduce the claimed numbers.

Writeup is live at the URL above. X post URL is filled in after posting, before any final_review flip.

## Buddy v5 fixes

H100 log: tracks/ft-gemma/judge-receipts/modal-recovered-ft-gemma-h100.log in this branch (fresh 6/12 x3 seeds, held-out 6/9 x3; claimed held-out stays conservative 5,6,6). A100 live fresh 5/12 disclosed.
Writeup: https://mouse-cosmic-home.lovable.app/ft-writeup (verified live). final_review false, not filed.

## V6 evidence/code in branch

Evidence in branch: tracks/ft-gemma/judge-receipts/modal-recovered-ft-gemma-h100.log (fresh 6/12 x3 seeds, held-out 6/9 x3; claimed held-out stays conservative 5,6,6). A100 live fresh 5/12 disclosed.
final_review false, not filed. X post URL still TBD.
