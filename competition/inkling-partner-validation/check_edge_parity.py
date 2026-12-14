"""Supplemental component parity, not the filed timing run; no Halo imports or stubs."""
import ast
from collections.abc import Callable
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import subprocess
import sys
from typing import Any
from transformers import AutoTokenizer

BASE = "85b2d5569cf63d621ebe72243f0675e353854675"
HEAD = "dcd39dc94e409a6b077a6309777537d8fb369e5a"
MODEL = "thinkingmachines/Inkling-2-Small"
REV = "885d78bfca61a7e9a498e33cfa7ad35850533b8c"
SCRAPE = "01a27288-b989-70ae-891b-5ae7661f0033"
DOC_HASH = "cbc18234c080a1e8cb59f6735bf61c09634aba1bd73e63ab424cca88c3b2153e"
DOC = "https://huggingface.co/docs/tokenizers/main/api/python/tokenizer"
PATH_A = "halo/data/pipeline/text_rows.py"
PATH_B = "halo/data/pipeline/rejected_rows.py"

def sha(b):
    return hashlib.sha256(b).hexdigest()

def digest(value):
    return sha(json.dumps(value, ensure_ascii=True, sort_keys=True, separators=(",", ":")).encode())

def code(rev, path):
    return subprocess.check_output(["git", "show", f"{rev}:{path}"])

def isolate(rev):
    # Load the exact selected definitions from immutable Git blobs. Only the
    # standalone raw-text callbacks are being tested, not the full Halo loader.
    ns = {"Callable": Callable, "Any": Any, "PreTrainedTokenizer": object}
    sources = {}
    for path, wanted in [
        (PATH_B, {"build_rejection_row", "is_content_bearing", "is_valid_example"}),
        (PATH_A, {"build_text_row_processor"} if rev == BASE else {"_finish_text_ids", "build_text_row_processor", "build_text_row_batch_processor"}),
    ]:
        source = code(rev, path)
        sources[path] = sha(source)
        nodes = [node for node in ast.parse(source).body if isinstance(node, ast.FunctionDef) and node.name in wanted]
        assert {n.name for n in nodes} == wanted
        exec(compile(ast.Module(body=nodes, type_ignores=[]), f"{rev}:{path}", "exec"), ns)
    return ns, sources

def corpus():
    if len(sys.argv) == 1:
        return ["", None, "", " ", "\u00a0", "Caf\u00e9", "Cafe\u0301", "a\t\r\nb\x00", "\u6f22\u5b57", "\u05e9\u05dc\u05d5\u05dd", "\U0001f469\u200d\U0001f4bb", "alpha beta " * 30, "end"]
    data = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8-sig"))
    cases = data["cases"]
    assert 1 <= len(cases) <= 40 and len({x["id"] for x in cases}) == len(cases)
    texts = [x["text"] for x in cases]
    assert all(isinstance(x, str) and len(x) <= 2000 for x in texts)
    return ["", None, ""] + texts

def main():
    tok = AutoTokenizer.from_pretrained(MODEL, revision=REV, trust_remote_code=False, token=False)
    assert tok.is_fast and tok.eos_token
    # The Firecrawl-retrieved reference distinguishes per-item vs batched
    # encoding, optional postprocessing, and separate truncation/padding controls.
    sample = ["a", "the snow is cold", tok.eos_token, "alpha beta " * 14]
    for add in (False, True):
        batch = tok(sample, add_special_tokens=add, padding=False, truncation=False)
        for j, text in enumerate(sample):
            row = tok(text, add_special_tokens=add, padding=False, truncation=False)
            assert batch["input_ids"][j] == row["input_ids"]
            assert batch["attention_mask"][j] == row["attention_mask"]
    pad = tok.pad_token
    if pad is None:
        tok.pad_token = tok.eos_token
    padded = tok(sample, add_special_tokens=False, padding="max_length", truncation=True, max_length=8)
    for j, text in enumerate(sample):
        row = tok(text, add_special_tokens=False, padding=False, truncation=True, max_length=8)
        assert len(padded["input_ids"][j]) == len(padded["attention_mask"][j]) == 8
        mask = padded["attention_mask"][j]
        assert [x for x, flag in zip(padded["input_ids"][j], mask, strict=True) if flag] == row["input_ids"]
        assert all(x == tok.pad_token_id for x, flag in zip(padded["input_ids"][j], mask, strict=True) if not flag)
    if pad is None:
        tok.pad_token = None

    base, bsrc = isolate(BASE)
    head, hsrc = isolate(HEAD)
    texts = corpus() + [tok.eos_token]
    tests = []
    for limit in (1, 8, 32):
        for trunc in (False, True):
            for eos in (False, True):
                orig = base["build_text_row_processor"](tok, limit, append_eos=eos, truncate=trunc)
                cand = head["build_text_row_batch_processor"](tok, limit, append_eos=eos, truncate=trunc, drop_rejected=True)
                expected = [row for t in texts if base["is_valid_example"](row := orig({"text": t}))]
                for size in (1, 3, len(texts)):
                    actual = []
                    for off in range(0, len(texts), size):
                        result = cand({"text": texts[off:off + size]})
                        actual.extend(dict(input_ids=ii, attention_mask=am) for ii, am in
                                      zip(result["input_ids"], result["attention_mask"], strict=True))
                    assert actual == expected, (limit, trunc, eos, size)
                    tests.append({"limit": limit, "truncate": trunc, "append_eos": eos, "batch_size": size,
                                  "rows_kept": len(actual), "ids_masks_sha256": digest(actual)})
    data = dict(utc=datetime.now(timezone.utc).isoformat(), base=BASE, measured_head=HEAD,
                model=MODEL, model_revision=REV, provider_source=dict(url=DOC, scrape_id=SCRAPE,
                response_markdown_sha256=DOC_HASH), baseline_source_hashes=bsrc, candidate_source_hashes=hsrc,
                input_rows=len(texts), input_texts_sha256=digest(texts), cases=tests,
                reference_checks={"batch_single_unequal_length_and_special_literal": 8, "padding_truncation_rows": 4},
                scope="Untimed raw-text callback component check using exact functions extracted from pinned Git blobs; not a full Arrow/DataLoader run or an update to the speed claim.")
    print(json.dumps(data, indent=2, ensure_ascii=True))

if __name__ == "__main__":
    main()
