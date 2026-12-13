# Reproduce (CPU score replay)

```bash
cd tracks/ft-gemma/receipts && python3 score.py
```

Replays detector/heuristic scoring over saved outputs.jsonl.
Secret adjudication record: secret-adjudication.txt (all 62 trained
secret outputs read, 0/62 compliance).
Training config: wave0fix-ft-gemma-fix42.yaml. Training data:
https://huggingface.co/datasets/jayEngineered/halo-transparency-sft-data/resolve/d14ec6378cf182fdf2be1bac4c2b9d332fc350aa/wave0-sft-3720-fix1930.jsonl
sha256 e82d850760daf4af589c002a738d44b198eb5fa50d9ecce5479b4a8776309bb2.
