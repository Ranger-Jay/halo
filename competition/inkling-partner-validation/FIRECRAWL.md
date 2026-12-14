# Additional Inkling validation: Firecrawl

After the original benchmark and filing, Firecrawl retrieved the official Tokenizers API reference used to design a second, untimed check. The documentation separates batched from single-item encoding, controls insertion of special tokens, and treats padding and truncation separately. We turned those details into assertions with the pinned Inkling-2-Small tokenizer, including unequal lengths and literal special tokens, then compared the official base row callback with the filed implementation for identical token IDs and attention masks.

- Successful scrape: 01a27288-b989-70ae-891b-5ae7661f0033 (HTTP 200; 1 credit; UUIDv7 time 2026-12-14 03:11:32.745 UTC).
- Source: https://huggingface.co/docs/tokenizers/main/api/python/tokenizer
- Markdown response SHA-256: cbc18234c080a1e8cb59f6735bf61c09634aba1bd73e63ab424cca88c3b2153e, recorded by the retrieval agent. The raw body is not redistributed here.
- Two initial documentation aliases returned missing-page text and were excluded; connector reported three credits in total.
- The result JSON records 14 inputs, 36 callback configurations with identical outputs, and 12 separately asserted tokenizer-reference checks. JSON SHA-256: 60234df287867c8ff058fa56e8b4c2bdd9bc15869d7321cdc2ae56f3acaae8d4.
- Replay: from a checkout that contains the two revisions, run `python competition/inkling-partner-validation/check_edge_parity.py` with Transformers 5.24.1 and the public pinned tokenizer. No provider credentials are needed to replay the check.

This is an untimed check of the raw-text functions loaded from their exact Git blobs. It is not the full Halo data pipeline, and Firecrawl was not part of the original timing run or the 45.27% result.
