# Agent Skills technical review · 2026-12-12

This is a content review of **two skill entries (four EN/RU documents)**, not a new completion claim for the [library-wide structural/link audit](materials-2026-12-12.md).

| Material | Correction | Reproducible evidence |
| --- | --- | --- |
| [Structured Output](../skills/structured-output.html) | Check refusal and completion status before decoding. Both strict-schema and JSON-mode examples validate the decoded object against the same schema. Errors never turn into made-up default records or trigger automatic retries. | The tests execute both documented functions in EN and RU, inject successful, refused, truncated, filtered, missing, malformed and wrong-shape responses and use real JSON Schema validation. They check that no second request follows a refusal or failure. |
| [Prompt Caching](../skills/prompt-caching.html) | Cache only through the explicit breakpoint after a stable developer prefix. Show both read and write counts; preserve missing data as unknown. Compare input, reads, writes by lifetime and output separately. | The tests execute the two localized snippets, check the request shape and dynamic suffix boundary, and exercise missing, zero and populated telemetry. |

Primary sources: [OpenAI Structured Outputs](https://developers.openai.com/api/docs/guides/structured-outputs) and [OpenAI Prompt Caching](https://developers.openai.com/api/docs/guides/prompt-caching). Previous benchmarks and their model identifiers remain unchanged.

Run `python -m pytest -q tests/test_ai_editorial_examples.py` after installing the project's `dev` extras. Provider calls are replaced by fixtures. These tests do not validate account access, bill actual cache writes, measure live latency savings or establish that every other example in the catalog works. A cache breakpoint is not a data retention setting.
