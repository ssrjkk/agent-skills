---
name: few-shot-learning
description: "Designs and curates few-shot examples to guide LLM behavior, including example selection, formatting, and ordering. Use for task specification without fine-tuning."
category: ai
tags: [prompt, few-shot, examples, in-context-learning, llm]
models: [sonnet, opus, gpt-6, gemini-3, glm-5]
version: 1.0.0
created: 2026-05-14
updated: 2026-09-29
---
# Few-Shot Learning

> Demonstrate a task in context without changing model weights.

## Quick Start

Save the complete Python block below as `demo.py` and run it. The fixture uses only synthetic data.

```bash
python3 -I -S demo.py
```

## When to Use

- Use demonstrations to clarify decision boundaries or formatting.
- Try zero-shot first; move to deterministic code for tasks with unambiguous rules.

## Best Practices

- Select examples from labeled training groups, not the held-out set.
- Include difficult near-boundary cases and minority labels; avoid duplicate or misleading labels.
- Stable ordering makes runs comparable. If selecting examples dynamically, record selected IDs and avoid cross-tenant retrieval.

## Dependencies

Python 3.11+ and its standard library; no downloads, credentials, or network.

## Examples

```python
import json

Example = tuple[str, str, str]
LABELS = {"billing", "technical", "unknown"}
DEMO: tuple[Example, ...] = (
    ("train-a", "I was charged twice", "billing"),
    ("train-b", "The page returns an error", "technical"),
    ("train-c", "Can you help?", "unknown"),
)
HOLDOUT: tuple[Example, ...] = (
    ("test-a", "My card charge is wrong", "billing"),
    ("test-b", "The app cannot open", "technical"),
    ("test-c", "I have a question", "unknown"),
)

def user_data(query: str, examples: tuple[Example, ...]) -> str:
    return json.dumps({
        "examples": [{"input": inp, "output": label} for _, inp, label in examples],
        "query": query,
    }, ensure_ascii=False)

def exact_count(outputs: tuple[str, ...], cases: tuple[Example, ...]) -> int:
    return sum(a in LABELS and a == label for a, (_, _, label)
               in zip(outputs, cases, strict=True))

instruction = "Classify query as billing, technical or unknown. Return the exact label."
assert not ({row[0] for row in DEMO} & {row[0] for row in HOLDOUT})
assert json.loads(user_data(HOLDOUT[0][1], ()))["examples"] == []
assert len(json.loads(user_data(HOLDOUT[0][1], DEMO))["examples"]) == 3
assert exact_count(("billing", "technical", "unknown"), HOLDOUT) == 3
assert exact_count(("billing", "Technical", ""), HOLDOUT) == 1
print("few-shot assembly and scoring: PASS")
```

## Step-by-Step

1. Define the label contract and an explicit unknown/ambiguous fallback.
2. Split by source/customer/document before curating examples to limit leakage.
3. Compare zero-shot vs few-shot on identical held-out cases, model and inference settings.
4. Record per-class results and input-token/latency changes; keep a separate final test set.

## Validation

- The fixture verifies example assembly, disjoint source groups and exact-match counting on prerecorded outputs, not learning or a causal uplift.
- Never label the result of this small regression fixture a benchmark. Invalid outputs count as misses, not discarded observations.

## Troubleshooting

- If a headline score rises but a minority class drops, inspect class-level outcomes and the actual examples selected before promoting the prompt.

## Resources

- [OpenAI: Prompt engineering and few-shot learning](https://developers.openai.com/api/docs/guides/prompt-engineering)
