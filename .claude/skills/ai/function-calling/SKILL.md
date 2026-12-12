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

> Wiring LLMs to real functions with tool calling.

## Quick Start
```bash
pip install openai
# declare tools, let the model call them, execute, and loop
```

## When to Use
- Letting the model query data, compute, or take actions
- Structured extraction into defined function inputs
- Agentic workflows that alternate reasoning and tool calls
- Reducing hallucination by constraining output to schemas

## Best Practices

### Tool Schemas
- Write clear, complete JSON schemas per function
- Use `description` on every param to guide the model
- Enforce `required` and sensible `enum`/`pattern`
- Keep parameter names self-explanatory

### Calling Loop
- Read `function_call` items, validate arguments, and return `function_call_output` items
- Support multiple tool calls in one response
- Echo the original `call_id` on every result
- Cap iterations to avoid runaway loops

### Validation & Recovery
- Validate arguments before execution
- Return structured errors that the model can read
- Never auto-execute dangerous tools without approval
- Log the full call trace for debugging

### Prompting
- Give the model context on when to call each tool
- Ask it to use tools instead of guessing answers
- Provide examples of tool usage in the system prompt
- Keep tool descriptions aligned with actual behavior

## Dependencies
```bash
pip install openai pydantic
# optional: instructor for schema-guided calls
```

## Examples

This example exposes only a local demonstration tool. Its data is fictional. Set OPENAI_MODEL to override the example model. previous_response_id uses provider-managed response state.

```python
import json
import os
from openai import OpenAI

client = OpenAI()
model = os.getenv("OPENAI_MODEL", "gpt-6.2-sol")
tools = [{
    "type": "function",
    "name": "lookup_sample_weather",
    "description": "Look up fictional weather for a training example.",
    "strict": True,
    "parameters": {
        "type": "object",
        "properties": {"city": {"type": "string"}},
        "required": ["city"],
        "additionalProperties": False,
    },
}]

def dispatch(name, arguments):
    if name != "lookup_sample_weather":
        return {"error": "unknown tool"}
    try:
        data = json.loads(arguments)
    except (TypeError, ValueError):
        return {"error": "expected a JSON object"}
    if not isinstance(data, dict) or set(data) != {"city"} or not isinstance(data["city"], str):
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
1. Write the tool functions you want the model to call.
2. Define JSON schemas with descriptions and required fields.
3. Send the first request with `tools` and user intent.
4. Dispatch only approved `function_call` items and return outputs with their call IDs.
5. Loop until the model returns a final text answer.
6. Validate args; return structured errors the model can use.
7. Add guardrails for dangerous actions.
8. Log traces; test with edge cases and malformed args.

## Validation
1. Model emits valid, schema-conforming calls for the test set
2. Multi-call responses are executed in order
3. Errors are surfaced back to the model for recovery
4. Loop terminates within the iteration cap
5. Dangerous tools require explicit approval

## Troubleshooting
- Model skips tools: add tool usage examples to the system prompt.
- Invalid JSON args: loosen schemas or use guided generation.
- Loops: cap iterations and detect repeated identical calls.
