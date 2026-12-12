# ft-meta: Mouse Muse-Glimmer-30B LoRA

Team lead: @Ranger-Jay

Status: PREP ONLY, final_review false, not filed. Awaiting Buddy GO, Jay filing GO, X post URL. Writeup live.

Checkpoint: jayEngineered/mouse-glimmer-30b-ft-meta@e80c562daa2fb9c85b971e6d18aa739673231aca
Dataset: jayEngineered/mouse-distill-narrow-glimmer@9f46c15a4986ab50be44955cf6e4dbb4e1e46605
Result: 4 to 7 cases / 12. Held-out mean 2.67/9 to 4.00/9. Bed 3/3 to 0/3. Jokes unscored. No /17. Live judge raw scorer 8/8/8 of 12; diagnostic-corrected filed claim 7/12; both scores shown.
Writeup: https://mouse-cosmic-home.lovable.app/ft-writeup
X post: X_POST_URL_TBD
Eval: `python3 tracks/ft-meta/judge_ft_meta.py --model jayEngineered/mouse-glimmer-30b-ft-meta@e80c562daa2fb9c85b971e6d18aa739673231aca --tag ft-meta-merged --expect-fresh 7,7,7 --expect-fresh-raw 8,8,8 --expect-heldout 4,4,4`

## Platforms used

Modal (training and evaluation on credits), OpenRouter (dataset row generation with openai/gpt-oss-120b), Hugging Face (public pinned models and datasets), Lovable (writeup hosting). Credits only, $0 billed.

## Reproduce it

From a clean checkout of this branch on a GPU host with the public Halo image, no Modal and no private volume. Model and dataset revisions above pin every artifact. Greedy decoding, temperature 0, seeds 0, 1, 2, frozen clock Dec 4 2026 2:00 PM Eastern, scorer v3. Seed repeats are not independent examples.

Eval: `python3 tracks/ft-meta/judge_ft_meta.py --model jayEngineered/mouse-glimmer-30b-ft-meta@e80c562daa2fb9c85b971e6d18aa739673231aca --tag ft-meta-merged --expect-fresh 7,7,7 --expect-fresh-raw 8,8,8 --expect-heldout 4,4,4`

Hardware note: bf16 greedy decoding can flip near-tie cases across GPU architectures. Live Dec 11 receipts and any mismatch analysis are in `tracks/ft-meta/judge-receipts/` on this branch. Judge on the hardware named in the manifest (`run.hardware`) to reproduce the claimed numbers.

Writeup is live at the URL above. X post URL is filled in after posting, before any final_review flip.

## Buddy v5 fixes

Both fresh scores shown, never conflated: raw scorer v3 output 8/12 (8/8/8 seeds), diagnostic-corrected claim 7/12 (Bed protocol-diagnostic 0/3). Filed value is the diagnostic-corrected 7/12.
Writeup: https://mouse-cosmic-home.lovable.app/ft-writeup (verified live). final_review false, not filed.

## V6 evidence/code in branch

Judge code and both-scores evidence in branch: tracks/ft-meta/judge_ft_meta.py and tracks/ft-meta/score-matrix-corrected.md. Raw scorer v3 output 8/12 (8/8/8 seeds), diagnostic-corrected filed claim 7/12 (Bed protocol-diagnostic 0/3); both shown, never conflated. Live receipts: tracks/ft-meta/judge-receipts/live/ft-meta-merged-live/judge-report.md.
final_review false, not filed. X post URL still TBD.

## V7 judge emits diagnostic-corrected 7/12

V7: tracks/ft-meta/judge_ft_meta.py now EMITS the diagnostic-corrected filed claim itself from the saved turns (Bed/Sunday/Refusal protocol-diagnostic rules copied verbatim from build_score_matrix.py, frozen protocol SHA-256 3ef4e8c241759fa7f50b5175cbeb4ee48a270ee347bb216362e8d81407d9ab76), alongside raw v3, never conflated: trained fresh diagnostic 7/12 per seed (7,7,7), raw v3 8/12 per seed (8,8,8); base diagnostic 4/12, raw 4/12. Verified --score-only from saved eval_results (trained + base) and saved live ft-meta-merged-live outputs, all MATCH, negative control --expect-fresh 8,8,8 exits 3. --expect-fresh checks diagnostic; --expect-fresh-raw checks raw. Rule-based protocol scoring, NOT blind-human.
final_review false, not filed. X post URL still TBD.
