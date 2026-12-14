# Platforms used: Inkling validation and writeup

Team lead: Jay R. ([Ranger-Jay](https://github.com/Ranger-Jay)).

Inkling's confirmation measured **45.27% higher CPU tokenization throughput** on the same fixed 100,000-row sample, against a 6.89% noise margin. The timed run and its original receipts are unchanged. Neither partner below was part of the timed run.

- **Firecrawl:** We retrieved the official Tokenizers API reference for a separate, untimed component parity check after the original filing. All 36 configurations across 14 inputs matched the original token IDs and attention masks. Three credits covered one successful retrieval and two document aliases that we excluded. [Test and receipt](FIRECRAWL.md).
- **OpenRouter:** We ran six draft statements through an overclaim audit using `openai/gpt-oss-120b` via Google. We used the audit to remove two unsupported claims: that partner tools caused the speedup and that Baseten credits had been restored. The provider record shows 273 input tokens, 564 output tokens, and $0.00022761 in API usage. [Audit and response](openrouter-audit.json). This was an AI-assisted editorial check, not an independent benchmark or human review.

## Separate exploratory note: Nebius

In a separate probe, `openai/gpt-oss-120b` answered four household questions with and without a grading cue. All eight responses were nonempty, and each response hash matched. The run recorded 784 input tokens, including 544 cached tokens, and 770 output tokens. $0.0005796 is the estimated ceiling at uncached input rates, not a settled charge. This was not used to develop, time, or verify the tokenization change. We make no Nebius partner claim for Inkling based on this probe. [Probe responses](nebius-probe.json).
