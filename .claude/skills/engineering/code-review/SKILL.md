---
name: code-review
description: "Review a diff against its behavior using prioritized, evidence-based findings and local regression checks."
category: engineering
tags: [code-review, quality, pull-request, best-practices, review, engineering]
models: [sonnet, opus, gpt-6, gemini-3, glm-5]
version: 1.1.0
created: 2026-09-20
updated: 2026-12-13
author: ssrjkk
---

# Code Review

> Review what changes for users, not just what changes in a diff.

## Quick Start
Choose the intended base and inspect the diff from the merge base. Run the branch's genuine tests only after reading what they execute.

```bash
git diff origin/main...HEAD
git diff --check origin/main...HEAD
```

## When to Use
- Before merging a change, especially when inputs, invariants, or output contracts change.
- When separating verified defects from questions and cleanup.

## Best Practices
- Check changed behavior, tests and affected call sites. Use a severity label, file/line, reproducible condition, impact and suggested direction.
- Assess defensive boundaries such as access control and resource limits without assuming a clean scanner proves safety.

## Dependencies
Git and Python 3.10+. No server, dependencies, or production data for this fixture.

## Examples
Save both files locally. The finding is a report bug, not a security exploit. Intended contract: a missing observation and an observed zero are distinct.

`report.py`

```python
def average(total: float, sample_count: int) -> float | None:
    """Return None for no observations, or the measured average."""
    if sample_count == 0:
        return None
    return total / sample_count
```

`check_report.py`

```python
from report import average

assert average(0, 0) is None
assert average(0, 2) == 0, "Measured zero must remain a number"
assert average(15, 3) == 5
print("Report contract OK")
```

## Step-by-Step
1. Capture the buggy zero branch: change `sample_count == 0` temporarily to `total == 0`.
2. Run the fixture and check that the measured-zero assertion fails.
3. Revert the temporary change and confirm all assertions pass.

```bash
python3 check_report.py
```

## Validation
A good finding: `report.py:3 [blocking]` returns no observation when two measurements sum to zero; callers hide a valid report. Branch on count instead, and add the boundary test. These assertions cover this contract only.

## Troubleshooting
If you can't run the tests, name the reason and describe the reading-only evidence without presenting an unverified suspicion as fact.

[Google review guidance](https://google.github.io/eng-practices/review/reviewer/looking-for.html) · [Git diff](https://git-scm.com/docs/git-diff)
