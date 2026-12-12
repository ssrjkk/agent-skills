---
name: structured-output
description: "Force LLMs to emit valid, schema-constrained structured output: JSON modes, function calling, JSON Schema validation, and error recovery. Use for reliable data extraction."
category: ai
tags: [structured-output, json, json-schema, llm, extraction, validation]
models: [sonnet, opus, gpt-6, gemini-3, glm-5]
version: 1.0.0
created: 2026-09-29
updated: 2026-12-12
author: ssrjkk
---
# Structured Output

> Getting LLMs to reliably emit valid, schema-constrained output.

## Quick Start
```bash
pip install openai pydantic jsonschema
# combine response_format with a JSON Schema for a schema-constrained response; handle refusals separately
```

## When to Use
- Data extraction into typed records
- API responses that must match a contract
- Tool/function arguments generation
- Reducing malformed-output handling

## Best Practices

### Schema Design
- Define a strict JSON Schema per output shape
- Use `additionalProperties: false` to reject surprises
- Keep schemas flat and primitive where possible
- Version schemas alongside your code

### Mode Selection
- Prefer the provider's `response_format` (json_object / json_schema)
- Use function/tool calling when the output feeds a tool
- Fall back to few-shot + validation for models without structured mode
- Never trust unvalidated text

### Validation & Recovery
- Validate every response against the schema
- Return a typed failure; never replace refused or invalid output with invented data
- Retry only recoverable errors, with a limit; do not retry refusals
- Log error categories instead of raw response contents

## Dependencies
```bash
pip install openai pydantic jsonschema
```

## Examples
```python
import json
import os
import openai
from jsonschema import validate

client = openai.OpenAI()

SCHEMA = {
    "type": "object",
    "properties": {
        "name": {"type": "string"},
        "age": {"type": "integer", "minimum": 0},
        "emails": {"type": "array", "items": {"type": "string"}},
    },
    "required": ["name", "age", "emails"],
    "additionalProperties": False,
}

class ModelRefusal(RuntimeError):
    pass


class IncompleteResponse(RuntimeError):
    pass


def read_json_object(response) -> dict:
    if not response.choices:
        raise IncompleteResponse("No completion choices")
    choice = response.choices[0]
    if choice.message.refusal:
        raise ModelRefusal("The model refused the request")
    if choice.finish_reason != "stop" or not choice.message.content:
        raise IncompleteResponse(f"Unusable completion: {choice.finish_reason}")
    value = json.loads(choice.message.content)
    if not isinstance(value, dict):
        raise ValueError("Expected a JSON object")
    validate(instance=value, schema=SCHEMA)
    return value


def extract(text: str) -> dict:
    resp = client.chat.completions.create(
        model=os.getenv("OPENAI_MODEL", "gpt-6.2-sol"),
        messages=[{"role": "user", "content": f"Extract from: {text}"}],
        response_format={"type": "json_schema", "json_schema": {"name": "person", "strict": True, "schema": SCHEMA}},
    )
    return read_json_object(resp)
```
A refusal or content filter is not a JSON error. Do not retry it automatically. For a truncated response, check the output limit separately and do not pass partial data downstream. Do not fabricate a record on failure.
```python
# Pydantic-based extraction
from pydantic import BaseModel, Field

class Person(BaseModel):
    name: str
    age: int = Field(ge=0)
    emails: list[str]

resp = client.chat.completions.parse(
    model=os.getenv("OPENAI_MODEL", "gpt-6.2-sol"),
    messages=[{"role": "user", "content": "The sample person is 30, email learner@example.test"}],
    response_format=Person,
)
choice = resp.choices[0]
if choice.message.refusal:
    raise ModelRefusal("The model refused the request")
parsed = choice.message.parsed
if choice.finish_reason != "stop" or parsed is None:
    raise ValueError("No structured response returned")
print(parsed.model_dump())
```
```python
# JSON mode fallback for providers without json_schema
def extract_json_mode(text: str) -> dict:
    resp = client.chat.completions.create(
        model=os.getenv("OPENAI_MODEL", "gpt-6.2-sol"),
        messages=[
            {"role": "system", "content": "Respond only with valid JSON matching the schema."},
            {"role": "user", "content": text},
        ],
        response_format={"type": "json_object"},
    )
    return read_json_object(resp)
```

## Step-by-Step
1. Define the exact output shape as a JSON Schema.
2. Pick the strictest mode the provider supports (schema > json_object > few-shot).
3. Implement extraction with the schema attached.
4. Check completion state and refusal before parsing, then validate the parsed object.
5. Limit retries for transient failures and report invalid output explicitly.
6. Log failure categories without collecting sensitive prompts or results.
7. Add tests with realistic inputs including edge cases.
8. Version schemas and monitor drift.

## Validation
1. All outputs parse as valid JSON
2. Every output satisfies the schema (validated programmatically)
3. Invalid inputs report an error instead of fabricating records
4. Retry recovery works without infinite loops
5. Contract changes are versioned

## Troubleshooting
- Output fails schema: tighten the prompt, add examples, or narrow the schema.
- `additionalProperties` errors: expected extra fields — adjust the schema.
- Model ignores format: switch to function calling or guided generation.
