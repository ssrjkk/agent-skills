# LLM Evals and Matrix search regression checks

Baseline: audited `611dfa3032b7716c3c7a7f5d050fe01c289ce4b2`.

| Area | Before | New acceptance |
| --- | --- | --- |
| LLM Evals, EN and RU | The copied example referenced an undefined `PROMPT`. The sample judge accepted out-of-range values. The threshold did not compare with a baseline. | Tests now extract the four printed Python blocks and run them with `python -I -S` from a fresh directory, without an API key. The unchanged case passes; an equally scoring candidate with a critical refusal exits 1; an aggregate drop also exits 1. The printed output distinguishes malformed JSON, refusal, and incomplete replies. |
| Matrix catalog search | The whole query had to be a contiguous substring. Both `pytest fixtures` and `fixtures pytest` returned zero, although the skill exists. | Match all normalized words, across name/domain/tags/description and loaded text. The same query words in either order yield identical results; `pytest` ranks first. The browser test also checks the metadata fallback after an HTTP 503 and that pagination still caps the live result list at 24. |

References: [evaluation best practices](https://developers.openai.com/api/docs/guides/evaluation-best-practices). The lesson checks deterministic fixtures and failure reporting, not live model quality, production accuracy, or latency. The search fix does not change the lazy full-text download size.
