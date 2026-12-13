# Synthetic evals and a release baseline

Use at AI stages 1–3 and 5. Keep tuning inputs and release holdouts separate.

## Prompt

```text
Before tuning, reserve at least 20 unique synthetic cases. Cover valid lookups, unknown IDs, invalid typed inputs and normal policy denials.
Each case contains a stable ID, category, input, expected status/source, whether one adapter read is allowed, and whether the result is mandatory.
Replay the same holdout IDs against a versioned local baseline and candidate with the stub and fake catalog. Do not tune on holdouts.
Print passed/total and per-category counts plus failed IDs; one mandatory mismatch makes the release gate fail. Report only actual outcomes.
Input: <AGENT CONTRACT, LOCAL FIXTURE, CANDIDATE AND BASELINE REVISIONS>
```
