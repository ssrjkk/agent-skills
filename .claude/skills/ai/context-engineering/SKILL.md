---
name: context-engineering
description: "Curate LLM context windows for quality and cost: system prompts, compaction, just-in-time retrieval, progressive disclosure, and token budgets. Use for effective agent context."
category: ai
tags: [context-engineering, context-window, tokens, agents, compaction, retrieval]
models: [sonnet, opus, gpt-6, gemini-3, glm-5]
version: 1.0.0
created: 2026-09-29
updated: 2026-09-29
author: ssrjkk
---
# Context Engineering

> Allocate a bounded input budget without elevating summaries or retrieved data into trusted instructions.

## Quick Start

Save the complete Python block below as `demo.py` and run it. The fixture uses only synthetic data.

```bash
python3 -I -S demo.py
```

## When to Use

- Use for long conversations, retrieval, and tool-heavy tasks.
- Manage immutable instructions, current task, recent turns and auxiliary material separately.

## Best Practices

- Reserve output space before allocating input. Model-specific tokenization and provider framing/tool overhead matter; do not slice characters and call them tokens.
- Never promote derived memory or retrieved text to system/developer authority. Carry provenance and expiry with memories.
- Evict duplicate, stale or low-priority material first. Preserve complete messages/tool pairs when restoring conversation state.

## Dependencies

Python 3.11+ and its standard library; no downloads, credentials, or network.

## Examples

```python
def cost(text: str) -> int:
    return len(text.encode("utf-8"))

def pack(rules: str, task: str, ranked: list[str], cap: int, reserve: int) -> dict[str, object]:
    if not 0 <= reserve <= cap:
        raise ValueError("invalid reserve")
    left = cap - reserve - cost(rules) - cost(task)
    if left < 0:
        raise ValueError("mandatory messages exceed budget")
    admitted: list[str] = []
    for item in dict.fromkeys(ranked):
        if item and cost(item) <= left:
            admitted.append(item)
            left -= cost(item)
    # Logical channels only; this structure is not a provider's message format.
    return {"trusted_instruction": rules, "task": task, "reference_data": admitted}

got = pack("Policy", "Task", ["é", "é", "long item", "ok"], 16, 2)
assert got == {
    "trusted_instruction": "Policy",
    "task": "Task",
    "reference_data": ["é", "ok"],
}
try:
    pack("Policy", "Task", ["ok"], 10, 1)
except ValueError:
    pass
else:
    raise AssertionError("mandatory overflow was ignored")
print("context packing: PASS")
```

## Step-by-Step

1. Pick an effective cap and reserve room for output, framing and tools.
2. Pack mandatory independent messages first. Fail explicitly if they exceed the budget.
3. Choose only relevant auxiliary records that fit as complete units; keep them in a lower-trust role or an explicit data envelope.
4. Verify the fully serialized request with provider-specific accounting and monitor real usage.

## Validation

- The fixture uses UTF-8 bytes as artificial units and reserves space; it neither estimates tokens nor proves provider fit.
- It verifies preservation of the instruction, whole-record packing, duplicate removal and overflow of mandatory content.

## Troubleshooting

- If compaction changes user decisions or permissions, recover authoritative state rather than trusting a generated summary.

## Resources

- [OpenAI: Conversation state and context windows](https://developers.openai.com/api/docs/guides/conversation-state)
