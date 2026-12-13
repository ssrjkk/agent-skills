---
name: clean-architecture
description: "Structure codebases with clean architecture: layers, dependency rule, use cases, ports and adapters. Use for maintainable large codebases."
category: engineering
tags: [clean-architecture, architecture, hexagonal, dependency-rule, use-cases]
models: [sonnet, opus, gpt-6, gemini-3, glm-5]
version: "1.1.0"
created: 2026-09-29
updated: 2026-12-13
author: ssrjkk
---
# Clean Architecture

Keep business rules independent of I/O through inward source dependencies. No framework, dependency-injection container, or exact number of layers is required.

## Quick Start

Use Python 3.10+ for the recipe. In a new directory, create the three modules below. The domain knows no persistence code, the use case owns the storage port it requires, and the outer composition boundary injects the adapter.

## When to Use

- Use boundaries when business rules outlive databases or interfaces, or when real I/O makes core tests expensive.
- For straightforward CRUD, a service function plus a tested data-access boundary may be enough; avoid empty layers.

## Step-by-Step

1. Identify one invariant and put it in the domain, independent of HTTP or persistence.
2. Model the use case's output dependency as an application port. Keep transport and storage types out of its contract.
3. Implement outside adapters and construct them near the entrypoint. Pass dependencies explicitly.
4. Test the core without infrastructure. Add independent contract or integration tests for real adapters and enforce inward imports in CI.

## Examples

Save each Python block under its first-line filename. The in-memory adapter is deliberately a test double, not a database.

```python
# domain.py
from dataclasses import dataclass


@dataclass(frozen=True)
class Order:
    amounts_cents: tuple[int, ...]

    def __post_init__(self) -> None:
        if not self.amounts_cents or any(value <= 0 for value in self.amounts_cents):
            raise ValueError("order needs positive amounts")

    @property
    def total_cents(self) -> int:
        return sum(self.amounts_cents)
```

```python
# application.py
from typing import Protocol

from domain import Order


class OrderWriter(Protocol):
    def save(self, order: Order) -> None: ...


def create_order(amounts_cents: tuple[int, ...], writer: OrderWriter) -> Order:
    order = Order(amounts_cents)
    writer.save(order)
    return order
```

```python
# test_ordering.py
import unittest

from application import create_order
from domain import Order


class MemoryWriter:
    def __init__(self) -> None:
        self.orders: list[Order] = []

    def save(self, order: Order) -> None:
        self.orders.append(order)


class OrderingTests(unittest.TestCase):
    def test_saves_exact_amount_and_rejects_invalid_order(self) -> None:
        writer = MemoryWriter()
        order = create_order((101, 202), writer)
        self.assertEqual(order.total_cents, 303)
        self.assertEqual(writer.orders, [order])

        for invalid in ((), (0,), (12, -1)):
            with self.assertRaises(ValueError):
                create_order(invalid, writer)
            self.assertEqual(writer.orders, [order])
```

## Validation

- Run `python -m unittest -v test_ordering`. Check exact money arithmetic and that validation occurs before persistence.
- Inspect imports as well as test behavior. This fixture validates source imports in these modules and in-memory behavior only; it does not validate database transaction or retry semantics.

## Troubleshooting

- An HTTP/storage type leaks into the core: map it to a small application input or result at the adapter boundary.
- Repository grows into a generic CRUD interface: define only operations required by the use case.
- Production adapter passes happy-path tests but fails on retries: define transaction ownership and idempotency explicitly and test on the actual database.

## References

- [Robert C. Martin: The Clean Architecture](https://blog.cleancoder.com/uncle-bob/2012/08/13/the-clean-architecture.html)
- [Python typing.Protocol](https://docs.python.org/3/library/typing.html#typing.Protocol)
