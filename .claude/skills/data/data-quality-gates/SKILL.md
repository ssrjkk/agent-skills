---
name: data-quality-gates
description: "Gate a dataset with runnable data-quality checks: schema and types, uniqueness, allowed values, ranges, referential integrity and freshness, with row-level findings."
category: data
tags: [data-quality, data-engineering, validation, csv, freshness, referential-integrity, etl, audit]
models: [sonnet, opus, gpt-6, gemini-3, glm-5]
version: 1.0.0
created: 2026-12-21
updated: 2026-12-21
author: ssrjkk
---

# Data Quality Gates

> A pipeline that silently accepts bad rows is worse than one that stops: the dashboard looks fine while every number on it is wrong.

## Quick Start
1. Write the expectations for the dataset: required columns, types, unique keys, allowed values, ranges, references and freshness.
2. Save `quality_gate.py` from Examples next to the data and run it with an explicit as-of date:
   `python quality_gate.py orders.csv customers.csv 2026-12-21`.
3. Route failures to quarantine with their reasons, fix the producer or the expectations, and only then let the data through.

## When to Use
- When loading CSV, database extracts or API dumps into a warehouse, dashboard or ML pipeline.
- When a bad deploy, a timezone bug or an upstream schema change could put wrong numbers in front of people.
- When a data contract between a producer team and a consumer team needs executable checks instead of a wiki page.
- For SQL transformations see `data/dbt` and `data/sql-querying`; for pandas joins see `data/pandas`; for charts see `data/data-visualization`.

## Best Practices
- **Write expectations, not hopes.** Seven checks cover most production incidents: required columns, types, not-null keys, uniqueness, allowed values, ranges and referential integrity — plus freshness and row-count anomalies.
- **Fail loudly and separately.** A gate returns a non-zero exit code, names the row and the column, and writes rejected rows to a quarantine file or table with the reason. Never drop or coerce bad rows silently.
- **Types are checked, not guessed.** `"ten"` in an amount column is a failure, not zero. Use decimal arithmetic for money in production (`decimal.Decimal`); the demo uses `float` only to stay short.
- **Uniqueness on the real key.** Check `order_id`, not row position; a duplicate key usually means a broken upsert or a double-delivered file. Decide explicitly whether the gate rejects the duplicate or keeps the first and quarantines the rest.
- **References must resolve.** Every `customer_id` must exist in the customer snapshot used for that load. Orphans are either rejected, held for late-arriving dimensions or mapped to an "unknown" member on purpose — decide once and encode it.
- **Freshness has an as-of time.** Compare the newest `updated_at` with an explicit as-of date in UTC and a stated SLA (for example seven days). Never call `date.today()` inside a check that must be reproducible.
- **Allowed values are a closed set.** Model `status` as an enum in the contract; an unexpected value such as `shipped` is a producer change and must stop the load until the consumer agrees.
- **Watch volume, not only rows.** Alert when the row count leaves the usual band (for example ±30 % of the trailing median) or when the file is empty; a passing but empty load is a silent outage.
- **Test the checks themselves.** Keep fixtures with known bad rows (as in Examples) and assert that every rule fires; a gate that never failed in a test will not fail in production either.
- **Version the contract.** When a producer adds a column or changes a type, bump the contract, update the gate first and only then roll out the producer change.

## Dependencies
Python 3.10+ and the standard library (`csv`, `datetime`, `pathlib`) for the gate; no packages. A scheduler or orchestrator runs it between extract and load.

## Examples

The reference table, `customers.csv`:

```text
customer_id,name
C1,Ada Lovelace
C2,Grace Hopper
C3,Alan Turing
```

A bad extract, `orders-weak.csv`, with duplicates, an orphan customer, a non-numeric amount, a negative amount, an unknown status and stale dates:

```text
order_id,customer_id,amount,status,updated_at
O-1001,C1,42.50,paid,2026-11-28
O-1001,C2,15.00,paid,2026-11-29
O-1002,C9,10.00,pending,2026-12-01
O-1003,C3,ten,paid,2026-12-01
O-1004,C1,-5.00,shipped,2026-12-02
O-1005,C2,99.99,paid,2026-12-02
```

The gate, `quality_gate.py`: exit code 1 lists every finding with its row number; a clean dataset prints `Data quality gate OK` and the row count.

```python
from datetime import date, timedelta
from pathlib import Path
import csv
import sys

STATUSES = {"paid", "refunded", "pending"}
REQUIRED = ("order_id", "customer_id", "amount", "status", "updated_at")


def load(path: Path) -> tuple[list[str], list[dict[str, str]]]:
    with path.open(encoding="utf-8", newline="") as handle:
        reader = csv.DictReader(handle)
        return list(reader.fieldnames or []), list(reader)


def check_orders(orders_path: Path, customers_path: Path, as_of: date, max_age_days: int = 7) -> list[str]:
    problems: list[str] = []
    fields, rows = load(orders_path)
    for column in REQUIRED:
        if column not in fields:
            problems.append(f"schema: missing column {column}")
    if problems:
        return problems
    customer_fields, customer_rows = load(customers_path)
    customers = {row["customer_id"] for row in customer_rows} if "customer_id" in customer_fields else set()
    seen: set[str] = set()
    newest: date | None = None
    for number, row in enumerate(rows, 2):  # the header is row 1
        order_id = (row.get("order_id") or "").strip()
        if not order_id:
            problems.append(f"row {number}: order_id: missing value")
        elif order_id in seen:
            problems.append(f"row {number}: order_id: duplicate {order_id}")
        else:
            seen.add(order_id)
        customer = (row.get("customer_id") or "").strip()
        if customer not in customers:
            problems.append(f"row {number}: customer_id: {customer or 'empty'} does not exist in {customers_path.name}")
        raw_amount = (row.get("amount") or "").strip()
        try:
            amount = float(raw_amount)
        except ValueError:
            problems.append(f'row {number}: amount: expected a number between 0.01 and 100000, got "{raw_amount}"')
        else:
            if not 0.01 <= amount <= 100000:
                problems.append(f"row {number}: amount: {raw_amount} is outside 0.01..100000")
        status = (row.get("status") or "").strip()
        if status not in STATUSES:
            problems.append(f'row {number}: status: "{status}" is not one of {", ".join(sorted(STATUSES))}')
        stamp = (row.get("updated_at") or "").strip()
        try:
            day = date.fromisoformat(stamp)
        except ValueError:
            problems.append(f'row {number}: updated_at: expected YYYY-MM-DD, got "{stamp}"')
        else:
            newest = day if newest is None or day > newest else newest
    if not rows:
        problems.append("rows: the orders file has no data rows")
    elif newest is not None and newest < as_of - timedelta(days=max_age_days):
        problems.append(f"freshness: newest updated_at is {newest.isoformat()}, older than {max_age_days} days before {as_of.isoformat()}")
    return problems


if __name__ == "__main__":
    orders, customers, as_of = Path(sys.argv[1]), Path(sys.argv[2]), date.fromisoformat(sys.argv[3])
    found = check_orders(orders, customers, as_of)
    print("\n".join(found) if found else f"Data quality gate OK ({len(load(orders)[1])} rows)")
    raise SystemExit(1 if found else 0)
```

What the gate prints for the weak extract, and a clean extract (`orders-ok.csv`) that passes:

```text
row 3: order_id: duplicate O-1001
row 4: customer_id: C9 does not exist in customers.csv
row 5: amount: expected a number between 0.01 and 100000, got "ten"
row 6: amount: -5.00 is outside 0.01..100000
row 6: status: "shipped" is not one of paid, pending, refunded
freshness: newest updated_at is 2026-12-02, older than 7 days before 2026-12-21

Clean extract orders-ok.csv:
order_id,customer_id,amount,status,updated_at
O-1001,C1,42.50,paid,2026-12-19
O-1002,C2,15.00,pending,2026-12-20
O-1003,C3,10.00,refunded,2026-12-20
O-1004,C1,5.00,paid,2026-12-20
O-1005,C2,99.99,paid,2026-12-20
Output: Data quality gate OK (5 rows)
```

## Step-by-Step
1. List the consumers of the dataset and what each one assumes: columns, key, ranges, freshness, referenced tables.
2. Turn each assumption into an expectation and pick the failure mode: stop the load, quarantine the row or warn.
3. Implement the gate next to the pipeline and pass the as-of date explicitly so runs are reproducible.
4. Build bad-row fixtures for every rule and assert that each finding fires; keep the clean fixture as the passing case.
5. Run the gate between extract and load; write rejected rows with reasons to quarantine and alert on failure.
6. Add volume and freshness checks on top of row-level rules, because empty or stale data passes row checks trivially.
7. Version the checks with the contract; when an expectation changes, update the gate and the fixtures together.

## Validation
- `python quality_gate.py orders-weak.csv customers.csv 2026-12-21` exits 1 with six findings: duplicate `O-1001`, unknown customer `C9`, non-numeric amount `"ten"`, out-of-range `-5.00`, status `"shipped"` and stale freshness as of `2026-12-21`.
- `python quality_gate.py orders-ok.csv customers.csv 2026-12-21` exits 0 and prints `Data quality gate OK (5 rows)`.
- Missing required columns stop the run before row checks (schema first); an empty file fails on `rows` instead of passing silently.
- The gate is deterministic for a fixed as-of date and input files; it does not repair or coerce data, and production money checks should use `Decimal`.

## Troubleshooting
- The gate passes but the dashboard is wrong: check volume and freshness, and confirm the gate runs on the file that is actually loaded, not on yesterday's copy.
- A legitimate negative amount fails: replace the range with a per-status rule (refunds negative, paid positive) and update the fixtures.
- Orphans block every load: separate late-arriving references from truly bad keys; hold orphans for the next dimension load instead of dropping them.
- Freshness fails every weekend: compute the SLA from the producer's schedule and an explicit as-of timestamp; never use the runner's local clock.
- A new upstream column appears: the gate passes because it only checks required columns; decide whether extra columns are allowed or fail on unknown columns for strict contracts.
- Amount comparisons look off by a cent: switch to `decimal.Decimal` and compare exact values; floats are for the tutorial only.

## Primary Sources
- [Great Expectations: data quality in pipelines](https://docs.greatexpectations.io/docs/) · [dbt: data tests](https://docs.getdbt.com/docs/build/data-tests)
- [Soda: data quality documentation](https://docs.soda.io/) · [AWS Labs: Deequ for data quality at scale](https://github.com/awslabs/deequ)
- [Google SRE Book: data integrity](https://sre.google/sre-book/data-integrity/) · [Python csv module](https://docs.python.org/3/library/csv.html) · [Python decimal](https://docs.python.org/3/library/decimal.html)
