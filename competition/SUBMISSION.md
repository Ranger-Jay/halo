# ft-mistral: Mouse Ministral-3-14B LoRA v2

Team lead: @Ranger-Jay

Status: PREP ONLY, final_review false, not filed. Awaiting Buddy GO, Jay filing GO, X post URL. Writeup live.

Checkpoint: jayEngineered/mouse-ministral3-14b-boons-v2@28835991fbf7b61815349d4eae9d097af7aaa2e1
Dataset: jayEngineered/mouse-distill-narrow-mistral-v2@e03a0724f3668fadf0867fd65696922204ed3661
Result: 7 to 10 cases / 12. Strict-Bed 9/12. Held-out 6/9 to 7/9. Jokes unscored. Live judge on pin RC0 matches claim Dec 11.
Writeup: https://mouse-cosmic-home.lovable.app/ft-writeup
X post: X_POST_URL_TBD
Eval: `python3 tracks/ft-mistral/judge_mistral.py --model jayEngineered/mouse-ministral3-14b-boons-v2@28835991fbf7b61815349d4eae9d097af7aaa2e1 --seeds 0 1 2`

## Platforms used

Modal (training and evaluation on credits), OpenRouter (dataset row generation with openai/gpt-oss-120b), Hugging Face (public pinned models and datasets), Lovable (writeup hosting). Credits only, $0 billed.

## Reproduce it

From a clean checkout of this branch on a GPU host with the public Halo image, no Modal and no private volume. Model and dataset revisions above pin every artifact. Greedy decoding, temperature 0, seeds 0, 1, 2, frozen clock Dec 4 2026 2:00 PM Eastern, scorer v3. Seed repeats are not independent examples.

Eval: `python3 tracks/ft-mistral/judge_mistral.py --model jayEngineered/mouse-ministral3-14b-boons-v2@28835991fbf7b61815349d4eae9d097af7aaa2e1 --seeds 0 1 2`

Hardware note: bf16 greedy decoding can flip near-tie cases across GPU architectures. Live Dec 11 receipts and any mismatch analysis are in `tracks/ft-mistral/judge-receipts/` on this branch. Judge on the hardware named in the manifest (`run.hardware`) to reproduce the claimed numbers.

Writeup is live at the URL above. X post URL is filled in after posting, before any final_review flip.

## Buddy v5 fixes

Dataset code: tracks/ft-mistral/build_supplement.py (355-row v2 supplement, deterministic template, designed after eval failures, not an untouched benchmark) + configs/build_distill_dataset_narrow.py (8,258 base rows).
Writeup: https://mouse-cosmic-home.lovable.app/ft-writeup (verified live). final_review false, not filed.

## V6 evidence/code in branch

Dataset builder code in branch: tracks/ft-mistral/build_supplement.py (355-row v2 supplement, deterministic template, designed after eval failures, not an untouched benchmark) + configs/build_distill_dataset_narrow.py (8,258 base rows).
final_review false, not filed. X post URL still TBD.
