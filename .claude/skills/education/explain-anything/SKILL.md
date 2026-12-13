---
name: explain-anything
description: "Teach a technical concept with a concrete trace, a runnable invariant, and transfer questions."
category: education
tags: [education, feynman-technique, onboarding, mental-models, architecture, diagrams, learning]
models: [sonnet, opus, gpt-6, gemini-3, glm-5]
version: 1.1.0
created: 2026-10-28
updated: 2026-12-13
author: ssrjkk
---

# Explain Anything

> Lead with the problem, trace one input, then run the smallest faithful model.

## Quick Start
Pick one question and identify the learner's starting point. Here: where can 4 be inserted in a sorted list without moving after existing 4s?

## When to Use
- Explaining an algorithm, a data flow, or one path through an unfamiliar repository.
- Catching an analogy that sounds plausible but does not predict edge cases.

## Best Practices
- Write a concrete failure mode first, and label where the analogy stops.
- State assumptions, candidate ranges, or invariants explicitly. Keep traces synchronized with real code.
- Ask the reader to predict a new outcome before sharing the answer; don't claim that a passing snippet proves learning.

## Dependencies
Python 3.10+ and the standard library only.

## Examples
A match-anywhere binary search may return the second 4, breaking insertion before duplicates. Maintain the half-open interval: indices below lo are too small, indices at or above hi already meet the threshold. Save the runnable block as `lower_bound.py`.

```text
values = [1, 4, 4, 9], target = 4
(lo, hi) = (0, 4), mid = 2, values[2] >= 4 -> hi = 2
(lo, hi) = (0, 2), mid = 1, values[1] >= 4 -> hi = 1
(lo, hi) = (0, 1), mid = 0, values[0] <  4 -> lo = 1
(lo, hi) = (1, 1) -> return 1
```

`lower_bound.py`

```python
from bisect import bisect_left


def lower_bound(values: list[int], target: int) -> int:
    lo, hi = 0, len(values)
    while lo < hi:
        mid = (lo + hi) // 2
        if values[mid] < target:
            lo = mid + 1
        else:
            hi = mid
    return lo


if __name__ == "__main__":
    cases = [([1, 4, 4, 9], 4, 1), ([], 1, 0), ([-2, -2, 0], 1, 3)]
    for values, target, expected in cases:
        assert lower_bound(values, target) == bisect_left(values, target) == expected
    print("Lower-bound examples OK")
```

## Step-by-Step
1. Trace the shown example.
2. Run the code and explain the invariant in your own words.
3. Before running, predict the result for an empty list and a target greater than all entries.

```bash
python3 lower_bound.py
```

## Validation
Empty returns 0; greater than all returns the length. A return equal to the length must not be indexed. Test a sorted list with negatives and duplicate entries. This model assumes stable, sorted input and constant-time indexing; insertion into a Python list still costs O(n).

## Troubleshooting
When the trace and code disagree, fix the trace before making the analogy more elaborate. For real code, prefer the standard library.

[Python bisect](https://docs.python.org/3/library/bisect.html)
