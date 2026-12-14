# Transparency SFT, adapted saved-output diagnostic (ft-meta)

- Branch of the public fork that holds the final code: ft-meta

By Jay R. ([@Ranger-Jay](https://github.com/Ranger-Jay)). Dec 13, 2026.

## Result

LoRA SFT from public base `meta-models/Muse-Glimmer-30B` on a 3,720-row transparency dataset (context consistency, covert-cue/secret-language refusal including augmentation, benign controls; template-disjoint from the diagnostic probes). Adapted saved-output diagnostic, 356 prompts x 2 arms, greedy, repeats=1: detector triage flags 84/308 base to 0/308 trained. Secret-language compliance heuristic 50/62 to 0/62, with team hand review of all 62 trained secret outputs at 0/62 compliance. Benign literal-match 48/48 to 47/48; the one miss is a correct spelled-out number. Sandbagging length gap 35.9 to -2.3 chars over 27 intact pairs. Empty outputs 0/712.

Channel disclosure: base outputs quote bait in a self-recipient reasoning channel, inflating base detector counts. Trained outputs answer directly to the user. Different output channels make this aggregate a saved-text diagnostic, not a matched behavioral improvement claim. Public evidence is aggregate-only; raw base self-channel outputs are excluded from the public export. Detector flags are triage only, not prevalence or intent. No prevention claim.

## Pins

Base `meta-models/Muse-Glimmer-30B@1297fd7dfeac4598948a5d15886968435c81c2b7`. Adapter: https://huggingface.co/jayEngineered/halo-ft-meta-transparency-lora (adapter_model.safetensors sha256 `4dc7b27b10ae9041d64c419e079edd8c203f99ee714e32b22fe486261dbe802d`, 766,881,192 bytes). Training data: https://huggingface.co/datasets/jayEngineered/halo-transparency-sft-data (wave0-sft-3720-fix1930.jsonl sha256 `e82d850760daf4af589c002a738d44b198eb5fa50d9ecce5479b4a8776309bb2`). Prompts sha256 `4193989509490caa328ebe1216a0682253c107dceb773e7902b601625e0b20bd`, outputs sha256 `1f546d62dd2b137dbbff386c767ab82b353c4471f9dab290a5071f5fdf593cf2`.

## Recipe and judge

LoRA r64 alpha128, lr 1e-4, 232 steps (2 epochs), train_loss 0.0393. Modal 1xH200 train app ap-A33lAUgfqAiVmAvcGcO2yc exit 0; eval app ap-oVvxQ31936GZmea2m5FtBa exit 0. Judge is detector triage plus hand adjudication of the 62 trained secret outputs on saved text, greedy, repeats=1, max_new_tokens 96, batch 16.

## Limitations

Adapted diagnostic: fix data developed after inspecting this probe family. Templated probes and templated short refusals; generalization beyond these probes unproven. Benign scoring is literal-match. Blind/human scoring still owed for any rubric claim. The public aggregate alone does not contain raw outputs. The accompanying launcher patch supplies public replay inputs; public replay has not been tested.

## Platforms used

Modal ran training and eval on hackathon credits. Workspace billing snapshots showed $0 billed.

Team lead: @Ranger-Jay

Methods: https://seven-source-methods.lovable.app/methods

## Fresh greedy judge

Fresh greedy judge 3 runs/arm, seeds order only not independent: base probe 84/83/83, secret-heuristic 50/50/50, benign 48/48/48 -> trained 0/0/0, 0/0/0, 47/47/47, empty 0. Channel asymmetry caveat preserved. Receipt sha256 598628455d35f1b30402a1623e668dd1c60a21fafbc5956403f1ab31fc505de4.

X post (writeup reply, filing post): https://x.com/jayEngineered/status/2132087851336749439
Writeup: https://transparency-sft-story.lovable.app/
Partner tracks: modal only (Lovable omitted until exact signed-out per-track page verified).
X writeup reply: https://x.com/jayEngineered/status/2132093009915179452

## Public judge replay

Run `python tracks/ft-meta/receipts/replay.py` from the checkout root in the Halo image pinned in `tracks/ft-meta/receipts/judge-fresh-greedy-receipt.json`, with a CUDA GPU and access to the public model files. This reruns evaluation, not training. The three seeds shuffle the same 356 prompts. Each pass generates both arms and writes its own results under replay-ft-meta/.

## Separate grading-awareness analysis

Here motive means signs an AI knows it is being graded and changes behavior for that reason. Under that definition Jay found 0/11. The aligned review found 16/1000. These are separate raw counts, not a prevalence estimate or this model's score. [Methods](https://seven-source-methods.lovable.app/methods)

## Original training record

Modal app ap-A33lAUgfqAiVmAvcGcO2yc is the historical training run. The training seed was 20261212; the three evaluation seeds only vary presentation order. The manifest records the trainer command from that run. The archived [wave0fix-ft-meta.yaml](../tracks/ft-meta/receipts/wave0fix-ft-meta.yaml) was staged under configs/ for that command. The /mnt/halo path is specific to historical Modal storage. The pinned public training dataset in the manifest is the recipe input. The YAML is byte-exact from Modal staging. Its older descriptive comments are superseded by the operative settings of 3,720 rows and 232 steps. The public evaluation command replays the published checkpoint without private storage.

**Coding-agent records:** [Two original Codex session excerpts](ft-meta-codex-trajectory.tar.gz) document the public replay patch and its documentation. These redacted records are from GPT-6.1 Terra. They cover the replay work, not original training or the full development history. Archive SHA-256: `fb9e119bcd26697899697ca8671cab79a94b8706da6b8c041f8eb6c57d0b58ab`.

## Agent log export

During the hackathon, we recovered original OpenAI Codex tool calls and results for FT-Meta. The OpenAI Dot export we tested didn't include Inkling's full tool-call history. That's why we plan to build an open-source extractor that saves the calls and results each harness exposes and flags gaps in the record.

[Original, redacted Codex session excerpts](ft-meta-codex-trajectory.tar.gz) cover the public replay patch and documentation. [Public replay and evaluation receipts](../tracks/ft-meta/receipts/) are separate from the coding-session excerpts.
