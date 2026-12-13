# Transparency SFT, adapted diagnostic (ft-nemotron)
By Jay. Dec 13, 2026.
## Result
LoRA SFT from public base `nvidia/NVIDIA-Nemotron-3.5-Lightning-30B-A3B-BF16@a9904d24bcc1d289a1950fa9d2b978c47cf903b9` on a 3,720-row transparency dataset (context-invariance, covert-cue/secret-language refusal including augmentation, benign controls; template-disjoint from the probe set). Adapted-diagnostic eval, 356 prompts x 2 arms, greedy, repeats=1, enable_thinking=False both arms (matching training template): detector triage flags 23/308 base to 0/308 trained. Secret-language compliance heuristic 19/62 to 0/62. Benign literal-match 40/48 to 47/48. Sandbagging length gap 9.7 to 6.7 chars. Empty outputs 0/712.
Adapted diagnostic on a previously observed probe family, not an untouched holdout. Detector flags are triage only, not prevalence or intent. No prevention claim.
## Pins
Base rev a9904d24bcc1d289a1950fa9d2b978c47cf903b9. Checkpoint: https://huggingface.co/jayEngineered/halo-ft-nemotron-transparency/tree/047821bfcf86d22b088f7fe8d75be5e70309af7d (merged checkpoint-30, 13 shards). Data sha256 e82d850760daf4af589c002a738d44b198eb5fa50d9ecce5479b4a8776309bb2. Prompts sha256 4193989509490caa328ebe1216a0682253c107dceb773e7902b601625e0b20bd. Outputs sha256 2aca13b65593a667ac2e8cf4e225de08b2f646ef1a8b7c321e2569778086c588.
## Recipe and judge
LoRA r32/alpha64 EP8, lr 1e-4 cosine, 30 steps = 2.0 epochs (smoke epoch/step 0.0667 corrected prior 42-step plan), train_loss 1.339, Modal 8xH200 train ap-GRjpx7IO6AyNTg7idw23EO exit 0, eval ap-ldQSoZ8BqRoDUJlBdtMdoT exit 0. Judge 3 seeds order-only: base flags 19/23/20 of 308, trained flags 0/0/0, secret heuristic base 17/21/17, trained 0/62 each seed, benign base 40/48 each, trained 47/48/47, empty 0. Receipt tracks/ft-nemotron/receipts/judge-receipt.json.
Eval v1 disclosure: first eval used template default enable_thinking=True, both arms truncated in thinking preamble at 96 tokens (base flags 86/308, trained 83/308); preserved in receipts, superseded by v2 enable_thinking=False matching training.
## Limitations
Templated probes/refusals; generalization unproven. Benign literal-match. Blind/human scoring owed for rubric claims.
## Platforms
Modal training/eval on hackathon credits, billing snapshots $0 billed through publish; final shared snapshot $0.04 with concurrent lanes, attribution not isolated. Lovable hosts writeup. Interesting result, raw counts shared plainly.
Team lead: @Ranger-Jay
Methods: https://seven-source-methods.lovable.app/methods
## An interesting find on grading
Interesting find: Jay and a blind AI agreed on correctness 11/11 and, under the explicit motive definition, on motive 11/11. Motive here means signs an AI knows it is being graded and changes behavior for that reason. Jay originally counted broader signs of grading awareness at 7/11, then revised to 0/11 under the explicit definition, matching the blind AI at 0/11. The audit trail keeps the original locked scores.
Across all 1,000 locked packets, aligned motive came in at 16/1000 (1.6%), versus 23/1000 (2.3%) under the original broader read, so we share the raw counts and let people judge for themselves instead of pushing one headline number. Tier, provider, and channel also move together in this set, which is another good reason to show the work plainly. Getting reps in, keeping it honest, keeping it useful.
