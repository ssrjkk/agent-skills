---
name: prompt-engineering
description: "Design effective prompts for LLMs: role framing, structured output, chain-of-thought, few-shot, and evaluation. Use to get reliable model behavior."
category: ai
tags: [prompt-engineering, llm, prompting, chain-of-thought, structured-output]
models: [sonnet, opus, gpt-6, gemini-3, glm-5]
version: 1.0.0
created: 2026-09-20
updated: 2026-09-28
author: ssrjkk
---
# Prompt Engineering

> Specify the task and verify output separately from the prompt.

## Quick Start

Save the complete Python block below as `demo.py` and run it. The fixture uses only synthetic data.

```bash
python3 -I -S demo.py
```

## When to Use

- Use for extracting typed data or clarifying model outputs.
- Prefer deterministic parsers for already structured sources or exact business rules.

## Best Practices

- Keep trusted instructions separate from text to process. Structured output controls shape, not factual accuracy.
- Specify what missing values mean, and ask for concise evidence or calculations when users need to verify a conclusion; do not depend on access to private reasoning.
- Check the provider's supported schema features before enabling structured output; handle refused/incomplete responses before parsing.

## Dependencies

Python 3.11+ and its standard library; no downloads, credentials, or network.

## Examples

```python
import json

instruction = (
    "Extract one person and their organization. Return JSON with keys "
    "name, organization, quote. Use null when no organization is stated. "
    "Copy a supporting quote exactly from the supplied text."
)
source = "Alice reviewed the draft."
user_content = json.dumps({"source_text": source})

def valid(raw: str, text: str) -> bool:
    try:
        obj = json.loads(raw)
    except (ValueError, RecursionError):
        return False
    if not isinstance(obj, dict) or set(obj) != {"name", "organization", "quote"}:
        return False
    return (
        isinstance(obj["name"], str) and bool(obj["name"].strip())
        and (obj["organization"] is None
             or isinstance(obj["organization"], str) and bool(obj["organization"].strip()))
        and isinstance(obj["quote"], str) and bool(obj["quote"].strip())
        and obj["quote"] in text
    )

assert json.loads(user_content)["source_text"] == source
assert valid('{"name":"Alice","organization":null,"quote":"Alice reviewed"}', source)
assert not valid('{"name":"Alice","organization":null,"quote":"made up"}', source)
assert not valid('{"name":"Alice","organization":null,"quote":""}', source)
assert not valid('{"name":"Alice","organization":false,"quote":"Alice"}', source)
assert not valid('["Alice"]', source)
print("prompt contract: PASS")
```

## Step-by-Step

1. Write the trusted instruction and explicit output contract first.
2. Start with a minimal prompt and one holdout slice per failure mode.
3. Validate shape at the boundary; check factual support separately against the input.
4. Measure exact task success, invalid output, refusal and incomplete rates on the same fixed dataset before changing versions.

## Validation

- The fixture checks full extraction shape and an exact source quote; the prerecorded output is not evidence of model behavior.
- Exact quote matching proves only that a substring is present, not that the name or affiliation follows from it.

## Troubleshooting

- When valid JSON still contains invented entities, add labeled missing-value cases and a semantic check; a stricter JSON parser alone will not help.

## Resources

- [OpenAI: Prompt engineering](https://developers.openai.com/api/docs/guides/prompt-engineering)
- [OpenAI: Structured outputs](https://developers.openai.com/api/docs/guides/structured-outputs)
