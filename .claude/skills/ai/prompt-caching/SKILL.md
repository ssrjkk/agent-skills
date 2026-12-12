---
name: prompt-caching
description: "Optimize LLM cost and latency with prompt caching: cacheable prefixes, provider-specific settings, context layout, and cache-aware prompting. Use for high-volume apps."
category: ai
tags: [prompt-caching, caching, llm, cost, latency, context, optimization]
models: [sonnet, opus, gpt-6, gemini-3, glm-5]
version: 1.0.0
created: 2026-09-25
updated: 2026-12-12
author: ssrjkk
---
# Prompt Caching

> Cutting LLM cost and latency by caching repeated prompt prefixes.

## Quick Start
```python
import os
from pathlib import Path
from openai import OpenAI

client = OpenAI()
model = os.getenv("OPENAI_MODEL", "gpt-6.2-sol")
# Use a sufficiently long, non-sensitive reference shared by the requests.
stable_prefix = Path("stable-prefix.txt").read_text(encoding="utf-8")
question = "Summarize the support policy for returns."
resp = client.responses.create(
    model=model,
    input=[
        {"role": "developer", "content": [{
            "type": "input_text", "text": stable_prefix,
            "prompt_cache_breakpoint": {"mode": "explicit"},
        }]},
        {"role": "user", "content": question},
    ],
    prompt_cache_key="support-workflow-v1",
    prompt_cache_options={"mode": "explicit", "ttl": "30m"},
)
details = getattr(resp.usage, "input_tokens_details", None)
print("cache reads:", getattr(details, "cached_tokens", None))
print("cache writes:", getattr(details, "cache_write_tokens", None))
```

The explicit breakpoint leaves the current question outside this request’s cache write. It does not change the provider’s data-retention policy. Compare cold and repeated requests with identical settings, separating uncached input, cache reads, writes by TTL and output. If a count or price is unavailable, do not claim savings.

## When to Use
- Chat with long system prompts or tool definitions
- Agents with large context that repeats across turns
- RAG apps where system instructions are stable
- High-volume endpoints where cost matters

## Best Practices

### Layout
- Put stable content first: system prompt, tools, static context
- Put dynamic content last: user turns, retrieved chunks
- Keep a stable prefix across all requests
- Minimum prefix size depends on provider and model

### Cache-Control
- Use the caching settings supported by the selected endpoint
- Set a TTL that matches your access pattern
- Don't cache secrets or per-user data
- Verify cache hits via usage metadata (`cached_tokens`)

### Design for Caching
- Keep the system prompt identical across calls
- Separate static tool definitions from dynamic input
- Reuse the same prefix for the whole conversation
- Batch ephemeral data at the end of the context

### Measurement
- Track cached vs uncached tokens in usage
- Measure latency improvement per request
- Monitor cache hit rate over time
- Compare cost before and after optimization

## Dependencies
```bash
pip install openai anthropic
```

## Examples

Configure caching in the OpenAI Responses request body, not in an HTTP Cache-Control header. Anthropic uses block-level cache controls. Check the current provider minimum prefix length and cache write pricing.

```python
import os
from anthropic import Anthropic

client = Anthropic()

def ask(question: str, stable_prompt: str) -> str:
    resp = client.messages.create(
        model=os.getenv("ANTHROPIC_MODEL", "claude-sonnet-5-5"),
        max_tokens=1024,
        system=[{"type": "text", "text": stable_prompt, "cache_control": {"type": "ephemeral"}}],
        messages=[{"role": "user", "content": question}],
    )
    print("cache read:", resp.usage.cache_read_input_tokens)
    print("cache written:", resp.usage.cache_creation_input_tokens)
    return "".join(block.text for block in resp.content if block.type == "text")
```

```python
def summarize_openai_cache(usage) -> dict:
    details = getattr(usage, "input_tokens_details", None)
    read = getattr(details, "cached_tokens", None)
    written = getattr(details, "cache_write_tokens", None)
    total = getattr(usage, "input_tokens", None)
    return {
        "input_tokens": total,
        "cache_read_tokens": read,
        "cache_write_tokens": written,
        "hit_fraction": read / total if read is not None and total else None,
    }
```

## Step-by-Step
1. Identify the stable prefix in your prompts (system, tools, static).
2. Move dynamic content to the end of the context.
3. Mark the prefix cacheable with the provider's mechanism.
4. Verify cache hits in usage metadata.
5. Measure latency and cost before/after.
6. Tune TTL and minimum tokens to your traffic.
7. Avoid caching per-user or secret data.
8. Monitor hit rate and keep the prefix byte-identical.

## Validation
1. Usage shows cached tokens on repeat requests
2. Latency drops for the cached portion
3. Cost per request decreases measurably
4. Responses stay correct after cache hits
5. Secrets are not in the cacheable prefix

## Troubleshooting
- No cache hits: prefix differs between calls — keep it byte-identical.
- Short prompts: raise the prefix above the provider minimum.
- Cache invalidation: changing the prefix invalidates; redesign for stability.
