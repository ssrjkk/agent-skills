---
name: margins
description: "Integrate and evaluate caller-side agent optimization without rewriting native cache prefixes; use for context budgets, recoverable logs, tool loops and paired usage measurement."
category: ai
tags: [agents, context, caching, evaluation, reasoning, tools]
models: [sonnet, opus, gpt-6, gemini-3, glm-5]
version: 1.1.0
created: 2026-12-12
updated: 2026-12-13
author: ssrjkk
---
# In the Margins

> Optimize the orchestration, not the language. No proxy, credentials or telemetry.

## Quick Start

Use the SDK from a host that owns the model request and context.

```python
from claude_skills.margins import Block, Capabilities, plan

result = plan(
    [Block("Stable instruction"), Block("Task")],
    Capabilities(model="explicit-model-id", client="my-client"),
    pinned_prefix=1,
    workload="support",
)
assert result.blocks[0].text == "Stable instruction"
assert not result.gate.enabled
```

## When to Use

- A tool agent produces measured, repetitive output.
- Model usage and task success can be observed.
- Cache prefixes and native reasoning must stay stable.
- The host has explicit read-only tool contracts and versioned state keys.
- Do not use it to weaken approval, security, or verification.

## Step-by-Step

1. Declare model and client capabilities rather than guessing from the brand.
2. Keep the cacheable prefix and tool definitions exactly as they were.
3. During opt-in calibration, mark known successful log streams as foldable.
4. Keep raw outputs available separately and never fold ambiguous diagnostics.
5. Record paired runs under the same model, client, mode, and workload.
6. Resume from reviewed checkpoints only when starting a new session.

```bash
agent-skills margins plan request.json
agent-skills margins record .private/margins pair.json
```

Reserve headroom for the next user message, native tool framing, and output.
Do not truncate source code, errors, tool results used as evidence, or test details.
Do not re-run a mutating call just because its result was ambiguous.
Inspect state or ask for the decision instead.

## Examples

### Recoverable calibration

In an offline rehearsal, opt in with a known-successful log stream and an explicit allowlist of duplicate lines. Calibration can demonstrate the transformation but cannot justify turning it on in production.
```python
from claude_skills.margins import Block, Capabilities, plan

line = "background heartbeat received"
prefix = Block("Stable instruction")
log = Block((line + "\n") * 30 + "test: 10 passed\n", "log", True, 0)
result = plan(
    [prefix, log],
    Capabilities(model="explicit-model-id", client="my-client"),
    pinned_prefix=1,
    workload="example-fixture",
    calibrate=True,
    safe_duplicate_lines=frozenset({line}),
)
assert result.blocks[0] is prefix
assert "test: 10 passed" in result.blocks[1].text
assert result.blocks[1].text != log.text
assert result.originals[1] is log
```



```python
from claude_skills.margins import ToolCall, ToolHistory

history = ToolHistory()
call = ToolCall("read_file", {"path": "README.md"}, "checkout:abc", True, True)
history.record(call, succeeded=True, result_reference="result:1")
assert history.advise(call).previous_result == "result:1"
```

The host resolves the reference and rechecks authorization. No tool runs here.
A materially changed workspace must have a new state key.
Load only approved local skills within the remaining context budget.

## Validation

```bash
python -m pytest tests/test_margins.py
agent-skills margins --help
```

Compare test outcomes, quality, cache hits, costs, and latency before enabling.
Count transport, orchestration, and optimizer overhead in paired totals.
If usage data is missing, do not claim savings or substitute invented tokens.
Provider-native compaction and unchanged original messages are the fallback.

## Failure and recovery

Treat an unknown tool outcome as unknown, not a failure to retry.
Inspect state independently before repeating anything with side effects.
Keep optimizer output separate from user instructions and trusted policy.
If a checkpoint cannot fit intact, ask for a reviewed smaller checkpoint.
Turn off optimization if a new log format or client integration is unclear.
Never infer a supported effort from the display name of a model.

## Measurement notes

Keep native settings stable across conditions in cold and warm cache runs.
Record the actual usage source and use null for unknown benchmark fields.
A dry run verifies plumbing; it cannot establish savings on a live model.
Do not send raw logs with the numeric measurements.
Compare against both the unchanged host and a concise-instruction baseline.
Open the library documentation for the pinned upstream comparator protocol.

## References

- [Repository Margins SDK and evaluation guide](https://github.com/ssrjkk/agent-skills/blob/main/docs/MARGINS-BENCHMARK.md)
- [OpenAI prompt caching and usage](https://developers.openai.com/api/docs/guides/prompt-caching)

Treat result reuse as advice, not execution. Reauthorize reference access and invalidate stale references if the permission scope or data changes. Observing an unchanged Python string does not prove cache reuse: inspect provider-reported usage with the actual request, tools, and endpoint.
