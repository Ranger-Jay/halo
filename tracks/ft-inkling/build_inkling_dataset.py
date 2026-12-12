#!/usr/bin/env python3
"""Canonicalize Mouse narrow SFT rows for the Inkling-2 chat template.

The Inkling-2 template renders assistant tool calls only in OpenAI
form: each call must be {"type": "function", "id": ..., "function":
{"name": ..., "arguments": {...}}}. The Mouse rows store the flat form
{"name": ..., "arguments": {...}}; the template raises on that form
(verified locally against the release template:
"'dict object' has no attribute 'function'"), so training on the raw
file would crash on the first tool-call row. This script rewrites the
1,663 tool-call rows (590 with multiple calls) into the canonical
form, assigning call_0, call_1, ... ids per message. Content,
ordering, and every other row pass through byte-identical in meaning.

Input:  data/mouse-distill-narrow.jsonl (8,258 rows)
Output: tracks/ft-inkling/mouse-distill-narrow-inkling.jsonl
"""
import json
import sys
from pathlib import Path

SRC = Path(__file__).parent.parent.parent / "data" / "mouse-distill-narrow.jsonl"
DST = Path(__file__).parent / "mouse-distill-narrow-inkling.jsonl"


def canonicalize(row: dict) -> dict:
    # Drop the all-null `image` key: its mere presence makes Halo
    # declare the run VLM (halo/data/vlm_detection.py), and the VLM
    # path refuses packing. Every row is text-only, so nothing is lost;
    # the composite model still loads and the text tower trains, exactly
    # like the shipped ultrachat example.
    row.pop("image", None)
    for m in row["messages"]:
        calls = m.get("tool_calls")
        if not calls:
            continue
        m["tool_calls"] = [
            {
                "type": "function",
                "id": f"call_{i}",
                "function": {"name": c["name"], "arguments": c["arguments"]},
            }
            for i, c in enumerate(calls)
        ]
    return row


def main() -> None:
    n_rows = n_calls = 0
    with open(SRC) as fin, open(DST, "w") as fout:
        for line in fin:
            if not line.strip():
                continue
            row = canonicalize(json.loads(line))
            n_rows += 1
            n_calls += sum(
                len(m.get("tool_calls") or []) for m in row["messages"]
            )
            fout.write(json.dumps(row, ensure_ascii=False) + "\n")
    print(f"wrote {DST}: {n_rows} rows, {n_calls} canonical tool calls")


if __name__ == "__main__":
    main()
