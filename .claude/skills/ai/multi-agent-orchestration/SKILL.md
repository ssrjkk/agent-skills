---
name: multi-agent-orchestration
description: "Route independent tasks to bounded workers with typed handoffs and explicit partial failures."
category: ai
tags: [multi-agent, orchestration, agents, coordination, workflows, teams]
models: [sonnet, opus, gpt-6, gemini-3, glm-5]
version: 1.0.0
created: 2026-09-29
updated: 2026-09-29
author: ssrjkk
---
# Multi-Agent Orchestration

## When to Use

Use separate workers when subtasks have clear inputs and independent results. Compare with a single workflow before adding model calls, extra state or coordination. The example counts words and lines in synthetic text; its two workers are ordinary functions.

## Quick Start

The demo needs no keys and makes no requests to external services.

```bash
python orchestration_demo.py
```

## Examples

<!-- bounded-ai-smoke -->
```python
from collections.abc import Callable
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass


@dataclass(frozen=True)
class Job:
    id: str
    kind: str
    text: str


@dataclass(frozen=True)
class Result:
    status: str
    value: int | None = None


def word_count(text: str) -> int:
    return len(text.split())


def line_count(text: str) -> int:
    if not text.strip():
        raise ValueError("cannot count a blank document")
    return len(text.splitlines())


WORKERS: dict[str, Callable[[str], int]] = {
    "words": word_count,
    "lines": line_count,
}


def orchestrate(jobs: list[Job]) -> dict[str, Result]:
    if len(jobs) > 6 or len({job.id for job in jobs}) != len(jobs):
        raise ValueError("batch too large or duplicate job ID")
    if any(len(job.text) > 2000 for job in jobs):
        raise ValueError("job text too long")
    with ThreadPoolExecutor(max_workers=2) as pool:
        pending = {
            job.id: pool.submit(WORKERS[job.kind], job.text)
            for job in jobs
            if job.kind in WORKERS
        }
        final: dict[str, Result] = {}
        for job in jobs:
            future = pending.get(job.id)
            if future is None:
                final[job.id] = Result("unsupported-kind")
                continue
            try:
                final[job.id] = Result("ok", future.result())
            except ValueError:
                final[job.id] = Result("invalid-input")
    return final


if __name__ == "__main__":
    jobs = [
        Job("one", "words", "red blue"),
        Job("two", "lines", "a\nb"),
        Job("bad", "lines", " "),
        Job("other", "unknown", "text"),
    ]
    for job_id, result in orchestrate(jobs).items():
        print(job_id, result.status, result.value)
```

## Step-by-Step

1. Define typed task IDs, work kinds and output statuses. State who owns each mutable resource before adding concurrent work.
2. Route only to explicitly registered workers. Validate each handoff and keep work limits per batch. Return results deterministically by job ID or input order.
3. For a real remote worker, set transport deadlines and make cancellation explicit. Retry only failures you classify as transient, with a bounded policy and idempotency for retriable effects.

## Validation

Save as `orchestration_demo.py` and run it on Python 3.11+. The two valid jobs report `ok 2`; the blank document reports `invalid-input`; the unknown kind reports `unsupported-kind`. Duplicate IDs and oversized batches raise before any work.

## Limits and Troubleshooting

The test demonstrates deterministic routing, bounds and partial failures, not speedup, remote coordination, model collaboration, robust task delivery or hard cancellation. A future timeout does not terminate a running thread, and exiting this executor waits for work. Keep its tasks bounded or use infrastructure that can safely enforce execution deadlines. Log IDs and outcomes rather than copying full worker inputs.

## References

- [Python executors and futures](https://docs.python.org/3/library/concurrent.futures.html)
- [Anthropic: parallelization and orchestrator-workers](https://www.anthropic.com/research/building-effective-agents)
