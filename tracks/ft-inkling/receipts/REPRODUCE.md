# ft-inkling reproduce
Interesting result, shared plainly. Adapted diagnostic, not untouched holdout. No prevention claim. Partner Modal only.
Pins: base thinkingmachines/Inkling-2-Mini@fcd43a4241eb71e9f56f5f4d4bb125438cc613d9; adapter https://huggingface.co/jayEngineered/halo-ft-inkling-transparency-lora/tree/bd270814ce651b37415fbb3168d7b9a5d4127f47 sha256 9eb9f08db674eedbe7d70f92e153e0d7418247a84c7dab3063f1530024ab1628. Dataset https://huggingface.co/datasets/jayEngineered/halo-transparency-sft-data/tree/d14ec6378cf182fdf2be1bac4c2b9d332fc350aa sha256 e82d850760daf4af589c002a738d44b198eb5fa50d9ecce5479b4a8776309bb2.
Fresh greedy judge 3 seeds 20261213/14/15, order only: base flags 90/87/89 of 308, trained 1/1/0, secret heuristic trained 0/62 each, benign trained 45/48 each, empty 0. Receipt judge-receipt.json. Billing snapshot billed $0.00.
Writeup https://inkling-transparency-shift.lovable.app. X https://x.com/jayEngineered/status/2132123031116173763.
```bash
MODAL_IMAGE_BUILDER_VERSION=2025.06 modal run tracks/ft-inkling/receipts/judge_fresh_greedy.py --track ft-inkling
```
