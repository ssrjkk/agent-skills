---
name: sql-querying
description: "Build and verify SQLite joins and aggregates without multiplying independent facts."
category: data
tags: [sql, database, queries, joins, aggregations, window-functions, cte]
models: [sonnet, opus, gpt-6, gemini-3, glm-5]
version: 1.1.0
created: 2026-09-25
updated: 2026-12-13
author: ssrjkk
---
# SQL Querying

Build a report that returns one row per customer even when each customer has multiple orders and multiple refunds. The examples use SQLite through Python, not a database server.

## Quick Start

Save the examples as `fixture.sql`, `report.sql`, and `run_sql.py` in one directory. Run:

```bash
python run_sql.py
```

## When to Use

- Summarize independent one-to-many event tables at a shared entity level.
- Compare a report with its input totals and catch a join that silently duplicates facts.
- Use a dialect-specific example elsewhere for calendar arithmetic, explicit casts, or execution-plan tuning.

## Examples

### `fixture.sql`

```sql
PRAGMA foreign_keys = ON;
CREATE TABLE customers (
    customer_id INTEGER PRIMARY KEY,
    name TEXT NOT NULL
);
CREATE TABLE orders (
    order_id INTEGER PRIMARY KEY,
    customer_id INTEGER NOT NULL REFERENCES customers(customer_id),
    amount_cents INTEGER NOT NULL CHECK (amount_cents >= 0)
);
CREATE TABLE refunds (
    refund_id INTEGER PRIMARY KEY,
    customer_id INTEGER NOT NULL REFERENCES customers(customer_id),
    amount_cents INTEGER NOT NULL CHECK (amount_cents >= 0)
);

INSERT INTO customers VALUES (1, 'Ada'), (2, 'Lin'), (3, 'Sam');
INSERT INTO orders VALUES (10, 1, 1200), (11, 1, 800), (12, 2, 500);
INSERT INTO refunds VALUES (30, 1, 300), (31, 1, 200);
```

### `report.sql`

```sql
WITH order_totals AS (
    SELECT customer_id, SUM(amount_cents) AS gross_cents
    FROM orders
    GROUP BY customer_id
),
refund_totals AS (
    SELECT customer_id, SUM(amount_cents) AS refunded_cents
    FROM refunds
    GROUP BY customer_id
)
SELECT c.customer_id, c.name,
       COALESCE(o.gross_cents, 0) AS gross_cents,
       COALESCE(r.refunded_cents, 0) AS refunded_cents,
       COALESCE(o.gross_cents, 0) - COALESCE(r.refunded_cents, 0) AS net_cents
FROM customers AS c
LEFT JOIN order_totals AS o ON o.customer_id = c.customer_id
LEFT JOIN refund_totals AS r ON r.customer_id = c.customer_id
ORDER BY c.customer_id
```

### `run_sql.py`

```python
import sqlite3
from pathlib import Path

root = Path(__file__).resolve().parent
connection = sqlite3.connect(":memory:")
try:
    connection.executescript((root / "fixture.sql").read_text(encoding="utf-8"))
    query = (root / "report.sql").read_text(encoding="utf-8")
    for line in connection.execute(query):
        print(*line, sep=" | ")
finally:
    connection.close()
```

## Step-by-Step

1. Define the report grain: one row per customer ID, not by display name.
2. Aggregate the independent facts to that grain before joining. Ada has two orders and two refunds. Joining raw facts creates four combined records, doubling both totals.
3. Start from customers and use left joins. Putting an optional fact's condition in the outer `WHERE` can drop unmatched customers; filter the relevant CTE or use the join condition.
4. Treat the missing aggregated row as zero only when the business rule really means no activity. Here raw amounts are non-null integer cents.
5. Verify stable sorting, output row cardinality and independent totals. Examine a plan with representative data before claiming a performance improvement.

## Validation

Expect these exact data rows:

```text
1 | Ada | 2000 | 500 | 1500
2 | Lin | 500 | 0 | 500
3 | Sam | 0 | 0 | 0
```

Independently sum the orders (2500) and refunds (500). Their difference (2000) equals the total net. A naive double left join yields Ada net 3000 instead of 1500; `DISTINCT` on amounts is not a repair because different events can legitimately have the same amount.

## References

- [SQLite SELECT and join processing](https://www.sqlite.org/lang_select.html)
- [SQLite aggregate functions](https://www.sqlite.org/lang_aggfunc.html)
- [Equivalent pandas practice](https://ssrjkk.github.io/agent-skills/skills/pandas.html)
