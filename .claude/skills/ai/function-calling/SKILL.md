---
name: function-calling
description: "Implement LLM function/tool calling: schemas, multi-call handling, validation, error recovery, and structured execution. Use for agent tool use."
category: ai
tags: [function-calling, tool-use, llm, structured-output, agents, json-schema]
models: [sonnet, opus, gpt-6, gemini-3, glm-5]
version: 1.0.0
created: 2026-09-25
updated: 2026-09-28
author: ssrjkk
---
# Function Calling

> Treat a model call request as data; the application decides whether anything runs.

## Quick Start

Save the complete Python block below as `demo.py` and run it. The fixture uses only synthetic data.

```bash
python3 -I -S demo.py
```

## When to Use

- Use when the assistant needs a typed lookup or calculation the application owns.
- A text answer or direct API handler is simpler if tool selection is unnecessary.

## Best Practices

- Use an explicit registry with narrow typed inputs and return values. Strict provider schemas improve shape conformance, not authorization.
- Enforce authorization and limits server-side before dispatch. Do not pass arbitrary paths, code, URLs or commands to a dispatcher.
- For state changes outside this example, require separate approval where appropriate and deduplicate retries with operation/idempotency keys.

## Dependencies

Python 3.11+ and its standard library; no downloads, credentials, or network.

## Examples

```python
import json

def dispatch(name: str, arguments: str) -> dict[str, str | int | bool]:
    if name != "sample_quote":
        return {"error": "unknown_tool"}
    if len(arguments) > 200:
        return {"error": "payload_too_large"}
    try:
        data = json.loads(arguments)
    except (ValueError, RecursionError):
        return {"error": "invalid_json"}
    if not isinstance(data, dict) or set(data) != {"quantity"}:
        return {"error": "invalid_arguments"}
    quantity = data["quantity"]
    if type(quantity) is not int or not 1 <= quantity <= 10:
        return {"error": "invalid_quantity"}
    return {"synthetic": True, "total_cents": 125 * quantity}

assert dispatch("sample_quote", '{"quantity":2}') == {
    "synthetic": True, "total_cents": 250,
}
assert dispatch("other", "{}") == {"error": "unknown_tool"}
assert dispatch("sample_quote", "{") == {"error": "invalid_json"}
assert dispatch("sample_quote", '{"quantity":true}') == {"error": "invalid_quantity"}
assert dispatch("sample_quote", '{"quantity":11}') == {"error": "invalid_quantity"}
assert dispatch("sample_quote", '{"quantity":2,"extra":0}') == {"error": "invalid_arguments"}
print("allowlisted local dispatch: PASS")
```

### Optional: OpenAI Responses adapter

This optional adapter requires the OpenAI Python SDK, an API key configured for the SDK, and `OPENAI_MODEL` set to a tool-capable model you can access. It makes network requests if you run it without a mock. The repository test uses a synthetic SDK fixture, not a live model.

```python
import json
import os
from openai import OpenAI

client = OpenAI()
model = os.environ["OPENAI_MODEL"]
tools = [{
    "type": "function",
    "name": "lookup_sample_weather",
    "description": "Look up fictional weather for a training example.",
    "strict": True,
    "parameters": {
        "type": "object",
        "properties": {"city": {"type": "string", "enum": ["Tokyo"]}},
        "required": ["city"],
        "additionalProperties": False,
    },
}]

def dispatch(name, arguments):
    if name != "lookup_sample_weather":
        return {"error": "unknown tool"}
    if not isinstance(arguments, str) or len(arguments) > 200:
        return {"error": "invalid payload"}
    try:
        data = json.loads(arguments)
    except (ValueError, RecursionError):
        return {"error": "expected a JSON object"}
    if not isinstance(data, dict) or set(data) != {"city"} or data["city"] != "Tokyo":
        return {"error": "expected a city name"}
    return {"city": data["city"], "sample_temp_c": 18, "synthetic": True}

response = client.responses.create(
    model=model, input="Use the demo tool for Tokyo and label the result synthetic.", tools=tools,
)
for round_number in range(4):
    calls = [item for item in response.output if item.type == "function_call"]
    if not calls:
        print(response.output_text)
        break
    if len(calls) > 8 or len({call.call_id for call in calls}) != len(calls):
        raise RuntimeError("Invalid number or duplicate call IDs")
    if round_number == 3:
        raise RuntimeError("Tool-call limit reached")
    results = [{
        "type": "function_call_output",
        "call_id": call.call_id,
        "output": json.dumps(dispatch(call.name, call.arguments)),
    } for call in calls]
    response = client.responses.create(
        model=model, previous_response_id=response.id, input=results, tools=tools,
    )
```

## Step-by-Step

1. Define a schema with required fields and closed objects. Register only supported names.
2. When adapting to an API, read that provider's current response-item contract and pair each result with the original call ID.
3. Validate name, payload shape and domain; treat failures as bounded structured results.
4. Bound rounds and total calls, and distinguish successful text, refusals and incomplete responses.

## Validation

- The example checks a local read-only toy quote, malformed JSON, unknown names and out-of-domain input. No model request is made.
- In integration testing, also cover multiple tool requests, duplicate IDs, timeout, partial failures and call-limit exhaustion.

## Troubleshooting

- If results never resolve, compare the API call ID with the returned output binding; a response ID or tool name is not a substitute.

## Resources

- [OpenAI: Function calling and strict mode](https://developers.openai.com/api/docs/guides/function-calling)
