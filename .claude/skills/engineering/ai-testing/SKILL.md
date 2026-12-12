---
name: ai-testing
description: "Review AI-assisted test proposals against independent expectations and deliberate local regressions."
category: engineering
tags: [testing, ai, test-generation, quality, automation]
models: [sonnet, opus, gpt-6, gemini-3, glm-5]
version: 1.1.0
created: 2026-05-14
updated: 2026-12-12
---
# AI-Assisted Testing

Use a model to propose cases, not to decide whether the tested code is correct. Take expected results from a written contract or authoritative example, independently of the implementation. Do not automatically execute generated code or install packages it proposes.

## Quick Start

Ask for candidate inputs and the reason each case matters. For this exercise the spec is: clamp integer quantities to the inclusive range 1–10. Ask for at least one input below, inside and above the range. Share a minimal sanitized contract unless you are authorized to send the project source.

| Candidate cases | Accept? | Why |
| --- | --- | --- |
| Only quantities 1, 5, 10 | No | All already-valid values pass even if clamping is accidentally removed. |
| Quantities 0, 1, 5, 10, 11 with independently checked outputs | Yes | They test both bounds and confirm that valid values are unchanged. |

## When to Use

Use a model for brainstorming around a defined contract. If the spec and implementation disagree, ask the owner to resolve it instead of generating tests to enshrine the current behavior. For undocumented legacy code, distinguish characterization tests (what happens now) from acceptance tests (what should happen).

## Examples

Save as `test_quantity.py`, then run `python -m pytest -q test_quantity.py`. The two deliberately broken implementations are local, synthetic comparison fixtures. Replace them with relevant, isolated regressions when adapting this exercise.

```python
import pytest


def clamp_quantity(quantity: int) -> int:
    return min(10, max(1, quantity))


THIN = [(1, 1), (5, 5), (10, 10)]
REVIEWED = [(0, 1), *THIN, (11, 10)]


@pytest.mark.parametrize(("quantity", "expected"), REVIEWED)
def test_quantity_contract(quantity, expected):
    assert clamp_quantity(quantity) == expected


def missing_lower_bound(quantity: int) -> int:
    return min(10, quantity)


def missing_upper_bound(quantity: int) -> int:
    return max(1, quantity)


@pytest.mark.parametrize("candidate", [missing_lower_bound, missing_upper_bound])
def test_thin_suite_misses_each_known_bug(candidate):
    assert all(candidate(quantity) == expected for quantity, expected in THIN)


@pytest.mark.parametrize(
    ("candidate", "rejected_inputs"),
    [(missing_lower_bound, [0]), (missing_upper_bound, [11])],
)
def test_reviewed_suite_catches_each_known_bug(candidate, rejected_inputs):
    assert [quantity for quantity, expected in REVIEWED if candidate(quantity) != expected] == rejected_inputs
```

Expected: nine tests pass. The coverage check intentionally demonstrates that the thin suite fails to catch either broken implementation while the reviewed suite catches both. It is not an automatic audit of all possible defects or a measurement of which model writes better tests.

## Step-by-Step

1. Start with the two-sided boundary spec and list how each expected value follows from it.
2. Review the candidate cases without changing the implementation. Reject proposals that omit a boundary or use the current implementation as the oracle.
3. Run the reviewed test file against the reference implementation. Compare results with the two known-wrong implementations before considering coverage.
4. Keep or discard candidate tests based on observations, not on the model's confidence.

## Validation

After saving the example, run:

```bash
python -m pip install pytest
python -m pytest -q test_quantity.py
```

Then replace the clamp function body with `return quantity` and rerun. Exactly the two out-of-range contract cases must fail. Restore the correct body afterward. A setup failure or import failure does not count as a caught behavior regression.

## Review Checklist

1. Write down the behavior and how you know the expected result. Never generate an oracle by calling the implementation under test.
2. Keep only proposals with a real assertion, a reason, and a controllable input. Check framework APIs against current docs.
3. Run the hand-reviewed tests in an isolated test environment. Do not write raw model responses to the project tree or make test regeneration an automatic response to lower coverage.
4. Verify a meaningful negative control: a known incorrect behavior that the reviewed suite must reject. Keep model judgment and line coverage separate from that evidence.

## References

- [pytest: parametrization](https://docs.pytest.org/en/stable/how-to/parametrize.html)
- [pytest: assertions](https://docs.pytest.org/en/stable/how-to/assert.html)
