# ft-gemma train report (checkpoint-42)

Base google/gemma-4-26B-A4B-it revision 4d7ae4984b7db7de8f8457170b3f1a419ee76d52.
LoRA r64 alpha128, target q/k/v/o_proj, lr 1e-4 cosine, warmup 3, packing,
max_length 4096, expert_parallel_size 8, 42 steps = 6 epochs over the
3,720-row transparency SFT set (sha256
e82d850760daf4af589c002a738d44b198eb5fa50d9ecce5479b4a8776309bb2).
Modal train app ap-h46SdLsA4XjSP257OeFvGr exit 0, 42/42 steps,
train_runtime 87.76s, train_loss 1.173, final step loss 0.003046.
Checkpoint-42 adapter_model.safetensors 91,948,840 B sha256
477a86c3e4d952a1b58d24c000eaa45f5e92390e34b936e759aab758b57d42ef.
Train delta $2.71 credits, billed $0.00 in workspace snapshots.
Loss near 0 and 6 epochs: memorization risk, disclosed.
