---
name: agent-development
description: "Build bounded agents with explicit tool validation, stopping rules and repeatable offline evaluations."
category: ai
tags: [agents, agentic, tool-use, orchestration, llm, workflows, autonomy]
models: [sonnet, opus, gpt-6, gemini-3, glm-5]
version: 1.0.0
created: 2026-09-20
updated: 2026-09-28
author: ssrjkk
---
# Agent Development

## When to Use

Use a tool loop only when the next step depends on a result. For a fixed sequence, prefer ordinary application code. This workshop fixture uses a deterministic planner and two synthetic notes, not an LLM or a real search API.

## Quick Start

The demo needs no keys and makes no requests to external services.

```bash
python agent_demo.py
```

## Examples

<!-- bounded-ai-smoke -->
```python
from collections.abc import Callable
from dataclasses import dataclass

NOTES = {"hours": "The demo opens at 09:00.", "room": "The demo meets in room B."}


@dataclass(frozen=True)
class Call:
    tool: str
    key: str


def run(decide: Callable[[tuple[str, ...]], Call | None], limit: int = 3):
    if limit < 1:
        raise ValueError("limit must be positive")
    observations: list[str] = []
    seen: set[Call] = set()
    for _ in range(limit):
        call = decide(tuple(observations))
        if call is None:
            return "finished", observations
        if call.tool != "read_note" or call.key not in NOTES:
            return "invalid-tool-or-key", observations
        if call in seen:
            return "repeated-call", observations
        seen.add(call)
        observations.append(NOTES[call.key])
    return "budget-exhausted", observations


def fixture(history: tuple[str, ...]) -> Call | None:
    if not history:
        return Call("read_note", "hours")
    return None


if __name__ == "__main__":
    status, notes = run(fixture)
    print(status, *notes, sep="\n")
```

## Step-by-Step

1. Write down the goal, allowed inputs, actions and stopping conditions. Use an allowlist checked by the application; never let planner output name arbitrary functions.
2. Keep tool results as untrusted data. Validate the provider tool-call envelope and arguments, save the exact call/result pairing, and never promote retrieved text into instructions.
3. Add step and call-count budgets, deadlines and a privacy-conscious trace. For external effects, bind explicit approval to the exact action and do not retry blindly.

## Validation

Save as `agent_demo.py` and run it with Python 3.11+. A successful run prints `finished` and the opening time. A fake planner can test invalid actions, repeat detection and exhausted steps without keys or network.

## Limits and Troubleshooting

This fixture does not test model decision quality, persistence, timeouts or approvals. Evaluate those separately with success, refusal and failure cases. Retain only necessary context and redact sensitive values from traces. Repeated actions are disallowed here by policy; a read on mutable state may intentionally repeat in a different workflow.

## References

- [OpenAI tool calling](https://platform.openai.com/docs/guides/function-calling)
- [Anthropic: Building effective agents](https://www.anthropic.com/research/building-effective-agents)
