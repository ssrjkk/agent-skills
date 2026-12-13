---
name: observability-llm
description: "LLM observability with Langfuse/LangSmith"
category: devops
tags: [observability, llm, langfuse, langsmith, tracing, monitoring]
models: [sonnet, opus, gpt-6, gemini-3, glm-5]
version: 1.0.0
created: 2026-05-14
updated: 2026-09-29
---
# LLM Observability

> Capture useful operational signals without exporting prompts or inventing usage.

## Quick Start

Save the complete Python block below as `demo.py` and run it. The fixture uses only synthetic data.

```bash
python3 -I -S demo.py
```

## When to Use

- Use for inference and retrieval paths with measurable latency, failures or token usage.
- Treat qualitative output evaluation as a separate concern from operational telemetry.

## Best Practices

- Use an explicit allowlist of attributes; do not record prompts, completions, credentials or per-user labels by default.
- Record measured usage from the provider when available; omit unknown values rather than reporting zero.
- Pin semantic convention revisions and SDKs; field names in this teaching fixture are local, not an OpenTelemetry protocol.

## Dependencies

Python 3.11+ and its standard library; no downloads, credentials, or network.

## Examples

```python
from math import isfinite

def observation(result: dict[str, object], seconds: float) -> dict[str, str | int | float]:
    if not isfinite(seconds) or seconds < 0:
        raise ValueError("invalid elapsed time")
    status = result.get("status")
    if status not in ("ok", "error", "timeout"):
        raise ValueError("invalid status")
    exported: dict[str, str | int | float] = {
        "status": str(status), "elapsed_seconds": seconds,
    }
    for key in ("input_tokens", "output_tokens"):
        value = result.get(key)
        if value is None:
            continue
        if type(value) is not int or value < 0:
            raise ValueError("invalid usage")
        exported[key] = value
    return exported

assert observation({"status": "ok", "prompt": "not exported", "input_tokens": 0}, 0.2) == {
    "status": "ok", "elapsed_seconds": 0.2, "input_tokens": 0,
}
assert "input_tokens" not in observation({"status": "error"}, 0.1)
try:
    observation({"status": "ok", "output_tokens": True}, 0.1)
except ValueError:
    pass
else:
    raise AssertionError("boolean was accepted as token usage")
print("minimal telemetry contract: PASS")
```

## Step-by-Step

1. Define signal units and coverage: seconds, counts, fraction of requests with reported usage.
2. Emit only bounded operation/model/status families. Keep correlation IDs in access-controlled tracing where needed.
3. Check with synthetic records before any real export; configure retention and redaction at collection and export.
4. Compare telemetry-enabled and disabled load runs to measure overhead before rollout.

## Validation

- The local test verifies omission of synthetic content, honest missing usage, retained zero and invalid measurement rejection.
- It does not test a collector or infer cost from tokens.

## Troubleshooting

- If token counts collapse to zero during an incident, check provider error metadata and the fraction of calls with usage before attributing it to traffic changes.

## Resources

- [OpenTelemetry: Gen AI semantic conventions repository](https://github.com/open-telemetry/semantic-conventions-genai)
- [OpenTelemetry: Handling sensitive data](https://opentelemetry.io/docs/security/handling-sensitive-data/)
