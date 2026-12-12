---
name: llm-evals
description: "Build evaluation suites for LLM applications: golden datasets, metrics, LLM-as-judge, regression gates, and CI integration. Use for trustworthy model behavior."
category: ai
tags: [llm-evals, evaluation, metrics, judge, testing, llm, regression]
models: [sonnet, opus, gpt-6, gemini-3, glm-5]
version: 1.1.0
created: 2026-09-25
updated: 2026-12-12
author: ssrjkk
---
# LLM Evals

> A regression gate that catches critical failures even when the average stays the same.

## Quick Start

Copy the four Python blocks in order into `eval_demo.py`. Run both commands. No keys or provider calls are needed.

```bash
python eval_demo.py unchanged
python eval_demo.py same-score
```

The first command exits 0. The second exits 1: both runs score 3/4, but the candidate refuses a critical case. Run `python eval_demo.py drop` to see a separate 3/4 → 2/4 regression.

## When to Use

- Compare two versions of the same application on one dataset.
- Keep blocking PR checks deterministic and diagnose critical failures without hiding them in an average.
- Separate offline harness tests from repeated live model evaluations.

## Best Practices

Build fixtures from representative synthetic or approved, redacted cases. Record a dataset version and case IDs. Use structured matching for structured output; call out malformed output, refusal and incomplete output separately. For subjective scoring, give a separately calibrated judge the question, answer, rubric and reference when available. Validate the score against the rubric range, check refusals and compare a sample with human labels.

## Dependencies

Python 3.10 and standard library only. This example exercises the harness using synthetic recorded replies, not a live model. Keep API keys and raw personal data out of fixtures. See [evaluation best practices](https://developers.openai.com/api/docs/guides/evaluation-best-practices).

## Examples

```python
import argparse
import json
from dataclasses import dataclass


@dataclass(frozen=True)
class Case:
    id: str
    input: str
    expected: dict[str, str | None]
    critical: bool = False


@dataclass(frozen=True)
class Reply:
    state: str = "complete"
    text: str | None = None


DATASET = "synthetic-extraction-v1"
CASES = (
    Case("required-name", "Alice works at Acme.", {"name": "Alice", "org": "Acme"}, critical=True),
    Case("no-company", "Bo called.", {"name": "Bo", "org": None}),
    Case("another-name", "Chen joined Beta.", {"name": "Chen", "org": "Beta"}),
    Case("null-fields", "There is no record.", {"name": None, "org": None}),
)
```

```python
def json_object(pairs: list[tuple[str, object]]) -> dict[str, object]:
    value = dict(pairs)
    if len(value) != len(pairs):
        raise ValueError("Duplicate JSON keys")
    return value


def outcome(case: Case, reply: Reply) -> str:
    if reply.state in {"refusal", "incomplete"}:
        return reply.state
    if reply.state != "complete" or not isinstance(reply.text, str):
        return "malformed"
    try:
        value = json.loads(reply.text, object_pairs_hook=json_object)
    except ValueError:
        return "malformed"
    if not isinstance(value, dict) or set(value) != set(case.expected):
        return "malformed"
    if any(field is not None and not isinstance(field, str) for field in value.values()):
        return "malformed"
    return "pass" if value == case.expected else "mismatch"


def evaluate(cases: tuple[Case, ...], replies: dict[str, Reply]) -> dict[str, str]:
    ids = {case.id for case in cases}
    if not ids or len(ids) != len(cases) or ids != set(replies):
        raise ValueError("Expected one reply per distinct case in a nonempty suite")
    return {case.id: outcome(case, replies[case.id]) for case in cases}
```

```python
def passed(rows: dict[str, str]) -> int:
    return sum(result == "pass" for result in rows.values())


def regressions(
    cases: tuple[Case, ...], baseline: dict[str, str], candidate: dict[str, str],
) -> list[str]:
    ids = {case.id for case in cases}
    if not ids or len(ids) != len(cases) or ids != set(baseline) or ids != set(candidate):
        raise ValueError("Compare the same nonempty dataset version and case IDs")
    failures = [
        f"{case.id}: {candidate[case.id]}"
        for case in cases if case.critical and candidate[case.id] != "pass"
    ]
    if passed(candidate) < passed(baseline):
        failures.append("overall pass count fell below baseline")
    return failures
```

```python
def demo() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("candidate", choices=["unchanged", "same-score", "drop"])
    mode = parser.parse_args().candidate
    baseline_replies = {case.id: Reply(text=json.dumps(case.expected)) for case in CASES}
    baseline_replies["null-fields"] = Reply(text="{broken")
    candidate_replies = dict(baseline_replies)
    if mode == "same-score":
        candidate_replies["required-name"] = Reply(state="refusal")
        candidate_replies["null-fields"] = Reply(text='{"name": null, "org": null}')
    elif mode == "drop":
        candidate_replies["no-company"] = Reply(state="incomplete")

    baseline = evaluate(CASES, baseline_replies)
    candidate = evaluate(CASES, candidate_replies)
    reasons = regressions(CASES, baseline, candidate)
    print(f"{DATASET}: baseline {passed(baseline)}/{len(CASES)}, candidate {passed(candidate)}/{len(CASES)}")
    for case in CASES:
        print(f"{case.id}: {baseline[case.id]} -> {candidate[case.id]}")
    print("BLOCK: " + "; ".join(reasons) if reasons else "PASS")
    return 1 if reasons else 0


if __name__ == "__main__":
    raise SystemExit(demo())
```

## Step-by-Step

1. Freeze the dataset version and distinguish critical cases.
2. Score the baseline and candidate using the same per-case rule.
3. Reject any critical failure and any aggregate drop.
4. Check failure details before interpreting scores.
5. For real model evaluations, record model snapshot, prompt, runs and uncertainty separately.

## Validation

- Both repeatable fixture variants generate the expected exit code.
- Changing a noncritical case to compensate for a critical failure cannot hide it.
- An incomplete or malformed response never silently becomes a passing record.

## Troubleshooting

- Mismatched case IDs: compare evaluations made against the same dataset version.
- Flaky live scores: repeat across a fixed suite and report variance. Pinning a model does not guarantee identical outputs.
- Unexpected judge result: validate the output, and review a sample with people rather than treating a changed aggregate as ground truth.
