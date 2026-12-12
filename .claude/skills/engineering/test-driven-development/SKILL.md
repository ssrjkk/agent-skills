---
name: test-driven-development
description: "Drive a behavior change with a red-green-refactor loop and a reproducible boundary regression."
category: engineering
tags: [tdd, testing, red-green-refactor, refactoring, test-first, engineering]
models: [sonnet, opus, gpt-6, gemini-3, glm-5]
version: 1.1.0
created: 2026-09-29
updated: 2026-12-12
author: ssrjkk
---
# Test-Driven Development

Drive a behavior change with an executable contract: red, green, then refactor. A red test is evidence only if it fails for the behavior you intended, not because an import or fixture is broken.

## Exercise: a shipping boundary

Rule: shipping is 500 cents below a 2,500-cent subtotal; shipping is free at and above that boundary. Subtotals below zero are invalid. Use integer cents so the boundary is exact.

Save the first block as `test_shipping.py`.

```python
import pytest

from shipping import shipping_cost


@pytest.mark.parametrize(
    ("subtotal", "expected"),
    [(2499, 500), (2500, 0), (2501, 0)],
    ids=["below-threshold", "at-threshold", "above-threshold"],
)
def test_shipping_cost(subtotal, expected):
    assert shipping_cost(subtotal) == expected


def test_negative_subtotal_is_rejected():
    with pytest.raises(ValueError, match="cannot be negative"):
        shipping_cost(-1)
```

For **red**, save the second block as `shipping.py` with `>=` changed to `>`. Run `python -m pytest -q`: exactly the `at-threshold` case should fail; the others should pass. If collection fails, fix the harness before interpreting the result.

For **green**, restore `>=` and rerun the tests.

```python
def shipping_cost(subtotal_cents: int) -> int:
    if subtotal_cents < 0:
        raise ValueError("subtotal cannot be negative")
    return 0 if subtotal_cents >= 2500 else 500
```

For **refactor**, extract the threshold and charge into named constants without changing the contract, then rerun all four tests. Keep assertions on the public result, not where the constants live.

## Use it well

- Start with the smallest observable behavior. Reproduce a reported defect before changing production code.
- To change behavior safely in poorly understood legacy code, first record the behavior you must preserve.
- Review what tests fail to detect. Coverage shows which lines ran; the deliberate boundary mutation shows one specific error the assertions catch.

## References

- [Agile Alliance: Test-Driven Development](https://agilealliance.org/glossary/tdd/)
- [pytest: parametrization](https://docs.pytest.org/en/stable/how-to/parametrize.html)
