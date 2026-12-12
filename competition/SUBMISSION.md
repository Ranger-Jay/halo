# ft-inkling: Mouse Inkling-2-Mini LoRA adapter

Team lead: @Ranger-Jay

Status: PREP ONLY, final_review false, not filed. Awaiting Buddy GO, Jay filing GO, X post URL. Writeup live.

Checkpoint: jayEngineered/mouse-inkling2-mini-boons-lora@a328228a7af65c3bc10754783fde170782190edb
Dataset: jayEngineered/mouse-distill-narrow-inkling@592f22f9b69e96945a7f52a103364f2d748179bb
Result: 2 to 4 cases / 9. Fresh tied 6/12 to 6/12, no net fresh lift. Adapter only, not merged. Jokes unscored. Live judge rerun Dec 11 RC0 held 4/4/4 fresh 6/6/6 totals match; per-case fresh swap vs replay flagged for Buddy.
Writeup: https://mouse-cosmic-home.lovable.app/ft-writeup
X post: X_POST_URL_TBD
Eval: `python3 tracks/ft-inkling/judge_ft_inkling.py --model jayEngineered/mouse-inkling2-mini-boons-lora@a328228a7af65c3bc10754783fde170782190edb --tag ft-inkling-adapter`

## Platforms used

Modal (training and evaluation on credits), OpenRouter (dataset row generation with openai/gpt-oss-120b), Hugging Face (public pinned models and datasets), Lovable (writeup hosting). Credits only, $0 billed.

## Reproduce it

From a clean checkout of this branch on a GPU host with the public Halo image, no Modal and no private volume. Model and dataset revisions above pin every artifact. Greedy decoding, temperature 0, seeds 0, 1, 2, frozen clock Dec 4 2026 2:00 PM Eastern, scorer v3. Seed repeats are not independent examples.

Eval: `python3 tracks/ft-inkling/judge_ft_inkling.py --model jayEngineered/mouse-inkling2-mini-boons-lora@a328228a7af65c3bc10754783fde170782190edb --tag ft-inkling-adapter`

Hardware note: bf16 greedy decoding can flip near-tie cases across GPU architectures. Live Dec 11 receipts and any mismatch analysis are in `tracks/ft-inkling/judge-receipts/` on this branch. Judge on the hardware named in the manifest (`run.hardware`) to reproduce the claimed numbers.

Writeup is live at the URL above. X post URL is filled in after posting, before any final_review flip.

## Buddy v5 fixes

Shared loader: both update-aware smoke arms route through one shared Inkling loader (AutoProcessor tokenizer + AutoModelForImageTextToText, pinned base revision; generic fallback never tried; only the trained arm attaches the pinned PEFT adapter). Dataset code: tracks/ft-inkling/build_inkling_dataset.py (canonicalizes the shared 8,258 rows) + configs/build_distill_dataset_narrow.py.
Writeup: https://mouse-cosmic-home.lovable.app/ft-writeup (verified live). final_review false, not filed.

## V6 evidence/code in branch

Dataset builder code in branch: tracks/ft-inkling/build_inkling_dataset.py (canonicalizes the shared 8,258 rows) + configs/build_distill_dataset_narrow.py. Shared loader: both update-aware smoke arms route through one shared Inkling loader; only the trained arm attaches the pinned PEFT adapter.
final_review false, not filed. X post URL still TBD.
