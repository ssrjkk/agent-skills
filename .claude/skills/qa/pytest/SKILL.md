---
name: pytest
description: "Test observable Python behavior with pytest: boundary cases, isolated fixtures, async results, and mocked dependencies. Start with examples that run without a service."
category: qa
tags: [pytest, python, testing, fixtures, mocking, parametrize, coverage]
models: [sonnet, opus, gpt-6, gemini-3, glm-5]
version: 1.1.0
created: 2026-09-26
updated: 2026-12-12
author: ssrjkk
---
# pytest

> Test a behavior that could break, not just a line that could run.

## Quick Start

In an activated virtual environment, install pytest. Save all four Python blocks from **Examples**, in order, into one file named `test_checkout.py`. Run this command from the directory containing the file.

```bash
python -m pip install pytest
python -m pytest -q test_checkout.py
```

Expect **7 passed**. Change `>= 3000` to `> 3000` in `shipping_fee` and rerun: exactly `test_shipping_fee[at-threshold]` should fail. Revert the change. That failure shows the suite detects the bug at the free-shipping boundary.

## When to Use

- Unit tests for decisions and edge cases.
- Local integration tests for stored data or cooperating components.
- Regression checks that reproduce a specific behavior before a fix.
- Tests of async behavior without live API calls.

## Best Practices

- Use names that describe the behavior; arrange inputs, call it, then assert the visible result.
- Parametrize boundaries and error cases with readable IDs.
- Use function-scoped fixtures by default. Share resources only when cleanup and isolation are clear.
- Keep pure unit tests independent of networks and ambient state. Use `tmp_path` for deliberate file-backed integration tests.
- Replace the dependency at its boundary; call real application logic and check what it returns or sends.

## Dependencies

The examples need only pytest and the Python standard library. In a project that already configures pytest-cov, measure the actual import package (replace `your_package`):

```bash
python -m pip install pytest-cov
python -m pytest tests/ --cov=your_package --cov-report=term-missing
```

Coverage identifies code that wasn't run, not assertions that detect wrong results.

## Examples

```python
import pytest


def shipping_fee(subtotal: int) -> int:
    if subtotal < 0:
        raise ValueError("negative subtotal")
    return 0 if subtotal >= 3000 else 299


@pytest.mark.parametrize(
    "subtotal, expected",
    [(2999, 299), (3000, 0), (3001, 0)],
    ids=["below-threshold", "at-threshold", "above-threshold"],
)
def test_shipping_fee(subtotal, expected):
    assert shipping_fee(subtotal) == expected


def test_negative_subtotal_is_rejected():
    with pytest.raises(ValueError, match="negative subtotal"):
        shipping_fee(-1)
```

```python
import sqlite3
from contextlib import closing


@pytest.fixture
def orders_db(tmp_path):
    database = tmp_path / "orders.db"
    with closing(sqlite3.connect(database)) as conn:
        conn.execute("CREATE TABLE orders (total INTEGER)")
        yield conn, database


def test_order_is_stored(orders_db):
    conn, database = orders_db
    with conn:
        conn.execute("INSERT INTO orders VALUES (?)", (3000,))
    with closing(sqlite3.connect(database)) as reopened:
        assert reopened.execute("SELECT total FROM orders").fetchall() == [(3000,)]
```

```python
import asyncio


async def checkout_summary():
    await asyncio.sleep(0)
    return {"shipping": shipping_fee(3001)}


def test_checkout_summary():
    assert asyncio.run(checkout_summary()) == {"shipping": 0}
```

```python
from unittest.mock import Mock


def show_shipping(subtotal, send):
    fee = shipping_fee(subtotal)
    send({"shipping": fee})
    return fee


def test_show_shipping_sends_calculated_fee():
    send = Mock()
    assert show_shipping(2999, send) == 299
    send.assert_called_once_with({"shipping": 299})
```

## Step-by-Step

1. Write down the expected behavior in terms the user would notice.
2. Add the smallest test that fails for the defect. Check that the failure is for the expected reason.
3. Fix the behavior, then run the same test and its neighboring edge cases.
4. Move resource setup into fixtures if multiple tests need it.
5. Run the full suite in CI; keep live service tests separate from the offline suite.

## Validation

- In the demo, the full suite passes and changing the boundary fails exactly one case.
- Tests check return values, persisted data, or calls made by real application code.
- The demo has no network requests, shared database, or fixed filesystem paths.

## Troubleshooting

- Use `-x` to stop at the first failure; it is not a full run.
- Use `--ff` to run known failures first. It depends on pytest's cache. Use `--lf` to rerun only last failures, then rerun the whole suite.
- If async tests in a larger project manage an event loop through pytest-asyncio, use its `@pytest.mark.asyncio` support instead of calling `asyncio.run()` inside an async test.
- See [pytest parametrization](https://docs.pytest.org/en/stable/how-to/parametrize.html), [fixtures](https://docs.pytest.org/en/stable/how-to/fixtures.html), and [cache options](https://docs.pytest.org/en/stable/how-to/cache.html).
