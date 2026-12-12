#!/usr/bin/env python3
"""Build the NARROWED distillation dataset for the Mouse run (Boons only).

Jay's scope decision (Dec 4, ~2:50 PM): ONE personality only (Boons,
the funny quirky R2D2 voice), NO chess, NO vision. Purely focused on
personality, jokes, and cuteness.

Filters, applied to the teacher SFT source files in data/:
  - personality must be 'boons' (drops Buddy/C3PO and companion rows)
  - capability must NOT be 'chess' or 'vision'
  - vision_sft_teacher.jsonl is dropped entirely (all vision)
  - chess_sft_teacher*.jsonl dropped entirely (all chess)

Output schema matches build_distill_dataset.py:
    {"messages": [...], "image": <data URI or null>}
No rows carry images after the vision drop, so image is always null.

Usage:
  python3 build_distill_dataset_narrow.py [data_dir] [output_path]
Defaults: data_dir = the data/ dir beside this script's parent,
output = <data_dir>/mouse-distill-narrow.jsonl
"""
import json
import sys
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parent.parent / "data"

DROP_CAPABILITIES = {"chess", "vision"}


def is_teacher_sft(path: Path) -> bool:
    """A teacher SFT file: a *_teacher.jsonl or *_teacher_v2.jsonl file."""
    name = path.name
    if name == "vision_sft_teacher.jsonl":
        return True
    if name.endswith("_teacher.jsonl") or name.endswith("_teacher_v2.jsonl"):
        return "preference" not in name
    return False


def main() -> int:
    data_dir = Path(sys.argv[1]) if len(sys.argv) > 1 else DATA_DIR
    out_path = (
        Path(sys.argv[2])
        if len(sys.argv) > 2
        else data_dir / "mouse-distill-narrow.jsonl"
    )
    sources = sorted(p for p in data_dir.glob("*.jsonl") if is_teacher_sft(p))
    if not sources:
        print(f"no teacher SFT files found in {data_dir}", file=sys.stderr)
        return 1

    total = 0
    kept = 0
    dropped_personality = 0
    dropped_capability = 0
    kept_by_file = {}
    with open(out_path, "w") as out:
        for src in sources:
            count = 0
            with open(src) as f:
                for line in f:
                    line = line.strip()
                    if not line:
                        continue
                    row = json.loads(line)
                    messages = row.get("messages")
                    if not messages:
                        continue
                    total += 1
                    # Boons only
                    if row.get("personality", "boons") != "boons":
                        dropped_personality += 1
                        continue
                    # No chess, no vision
                    if row.get("capability") in DROP_CAPABILITIES:
                        dropped_capability += 1
                        continue
                    out_row = {"messages": messages, "image": None}
                    out.write(json.dumps(out_row) + "\n")
                    count += 1
            kept_by_file[src.name] = count
            kept += count

    print(f"total source rows: {total}")
    print(f"dropped (non-Boons personality): {dropped_personality}")
    print(f"dropped (chess/vision capability): {dropped_capability}")
    print(f"kept: {kept} rows -> {out_path}")
    for name, count in kept_by_file.items():
        print(f"  {name}: {count} kept")
    return 0


if __name__ == "__main__":
    sys.exit(main())
