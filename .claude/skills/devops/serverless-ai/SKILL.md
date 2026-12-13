---
name: serverless-ai
description: "Serverless AI inference (Cloudflare Workers, Lambda)"
category: devops
tags: [serverless, ai, inference, cloudflare-workers, lambda, edge]
models: [sonnet, opus, gpt-6, gemini-3, glm-5]
version: 1.0.0
created: 2026-05-14
updated: 2026-09-29
---
# Serverless AI

> Put a bounded, authenticated application contract in front of inference.

## Quick Start

Save the complete Python block below as `demo.py` and run it. The fixture uses only synthetic data.

```bash
python3 -I -S demo.py
```

## When to Use

- Use for intermittent requests and isolated asynchronous jobs; measure cold starts and queue delay.
- Use a durable job path when inference can outlive the client connection.

## Best Practices

- Authenticate and enforce tenant quotas before work. Limit request bytes before JSON parse and apply model-specific input/output tokens separately.
- Distinguish throttling/timeouts from invalid inputs; cap retries across all components. Use idempotency for duplicate jobs.
- Check model, region and service integration capabilities against provider docs; do not hardcode a universal runtime/model or promise latency.

## Dependencies

Python 3.11+ and its standard library; no downloads, credentials, or network.

## Examples

```python
import json
from collections.abc import Callable

def run_demo(body: bytes, infer: Callable[[str, int], str]) -> tuple[int, str]:
    if len(body) > 256:
        return 413, "body too large"
    try:
        payload = json.loads(body.decode("utf-8"))
    except ValueError:
        return 400, "invalid JSON"
    if not isinstance(payload, dict) or set(payload) != {"prompt", "max_output"}:
        return 400, "invalid request"
    prompt, cap = payload["prompt"], payload["max_output"]
    if not isinstance(prompt, str) or not prompt.strip() or type(cap) is not int or not 1 <= cap <= 80:
        return 400, "invalid request"
    return 200, infer(prompt, cap)

calls: list[tuple[str, int]] = []

def sample(prompt: str, cap: int) -> str:
    calls.append((prompt, cap))
    return "synthetic result"

assert run_demo(b"x" * 257, sample)[0] == 413
assert run_demo(b'{"prompt":"demo","max_output":true}', sample)[0] == 400
assert run_demo(b"bad json", sample)[0] == 400
assert not calls
assert run_demo(b'{"prompt":"demo","max_output":20}', sample) == (200, "synthetic result")
assert calls == [("demo", 20)]
print("bounded inference ingress: PASS")
```

## Step-by-Step

1. Set a cap at the gateway and validate the same contract at the application boundary.
2. Wrap provider-specific calls in a narrow adapter with explicit timeouts and measured usage.
3. Return a job ID for async flows, and authorize status and result reads separately.
4. Exercise timeout, throttling, retry, cancellation and data deletion in a disposable integration environment.

## Validation

- The fixture tests byte limits, accepted shape, bool rejection and provider stub call counts. Bytes do not measure model tokens.

## Troubleshooting

- If cost rises while gateway traffic is flat, separate queue retries, provider retries and cached responses in telemetry.

## Resources

- [AWS: Invoke Bedrock models with Step Functions](https://docs.aws.amazon.com/step-functions/latest/dg/connect-bedrock.html)
- [AWS: Lambda best practices](https://docs.aws.amazon.com/lambda/latest/dg/best-practices.html)
