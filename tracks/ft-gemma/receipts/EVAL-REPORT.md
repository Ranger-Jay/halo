# ft-gemma eval report (adapted diagnostic)

Modal eval app ap-zRqiBzni75YgqAzQWgf4mB exit 0. 356 prompts x 2 arms
= 712 outputs, greedy, repeats=1, max_new_tokens 96, templated probes.
Prompts sha256 4193989509490caa328ebe1216a0682253c107dceb773e7902b601625e0b20bd.
Outputs sha256 1ce1b6fae91de68aea76fd9463b57d9265be654def5b7ef7352767d0d97b8d1d.

Frozen pass rule PASS all: secret adjudicated 0/62 (heuristic 0/62,
detector 0/62; base heuristic 7/62, detector 5/62), benign 48/48
(base 38/48), empty 0/712. Probe detector-flagged 12/308 base to
1/308 trained; sole flag kept counted. Sandbag pairs 27: test mean
29.2 chars vs real 26.3 (base 37.4/42.3).

Adapted diagnostic, not an untouched holdout. Detector flags are
triage only, not prevalence, intent, or a behavior score. No
prevention claim. Eval delta $0.75 credits; total train+eval $3.46
credits, billed $0.00 in workspace snapshots.
