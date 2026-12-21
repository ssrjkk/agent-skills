---
name: query-plans
description: "Read query plans and fix slow queries: full scans, missing or covering indexes, non-sargable predicates, sort spills, keyset pagination and N+1 patterns checked on SQLite."
category: database
tags: [database, sql, query-plan, indexes, performance, sqlite, explain, audit]
models: [sonnet, opus, gpt-6, gemini-3, glm-5]
version: 1.0.0
created: 2026-12-21
updated: 2026-12-21
author: ssrjkk
---

# Query Plans

> A query is only as fast as its plan. Read the plan first, then add the index the plan is asking for — not the index you guessed.

## Quick Start
1. Run the query under `EXPLAIN QUERY PLAN` (SQLite), `EXPLAIN (ANALYZE, BUFFERS)` (PostgreSQL) or `EXPLAIN` (MySQL) on production-like data.
2. Look for `SCAN`, `USE TEMP B-TREE FOR ORDER BY`, large row estimates and nested loops; write the index that turns the scan into a `SEARCH … USING INDEX`.
3. Assert the new plan in a test (`index_used(...)`) so a dropped or broken index fails CI instead of production.

## When to Use
- When a list, report, search or dashboard query gets slower as the table grows.
- When adding an index, changing a composite index or rewriting a `WHERE` / `ORDER BY` clause.
- When pagination uses a large `OFFSET`, or a page issues the same query once per row (N+1).
- For schema changes that add indexes safely see `database/schema-migrations`; for engine-specific details see `database/postgresql`, `database/mysql` or `database/sqlite`.

## Best Practices
- **Read the plan, not the stopwatch.** One fast run on a warm cache hides the scan; run `EXPLAIN` on realistic row counts and look at what the engine intends to do. Measure elapsed time separately from the plan.
- **Know the nodes.** `SCAN table` is a full table scan; `SEARCH table USING INDEX` is a seek plus lookup; `SEARCH table USING COVERING INDEX` answers from the index alone; `SCAN table USING COVERING INDEX` is a full index scan and still reads every entry. `USE TEMP B-TREE FOR ORDER BY` or `GROUP BY` means the sort did not fit the index.
- **Design composite indexes left to right.** Equality columns first, then range or sort columns: `(tenant_id, kind, created_at)` serves `WHERE tenant_id = ? AND kind = ? ORDER BY created_at DESC` for both filtering and ordering.
- **Keep predicates sargable.** Put the bare column on the left: `created_at >= ? AND created_at < ?` instead of `date(created_at) = ?`; `substr(kind, 1, 3) = 'log'` cannot seek an index on `kind`. Rewrite the predicate or create an expression index that matches it exactly; watch for implicit casts between text and integer columns.
- **Cover hot reads.** Select only the columns you need and let an index cover them (all columns in the index, or `INCLUDE` in PostgreSQL): the plan reports `USING COVERING INDEX` and skips the table lookup.
- **Index for selectivity, not for symmetry.** An index on a low-cardinality column alone rarely helps; use a composite index or a partial index for the hot subset (`CREATE INDEX ... ON events (created_at) WHERE kind = 'purchase'`).
- **One index per access path.** Each index costs writes, storage and vacuum work; remove unused indexes and check that two indexes do not duplicate each other's prefix.
- **Paginate by keys, not by offset.** `WHERE (created_at, id) < (?, ?) ORDER BY created_at DESC, id DESC LIMIT 20` uses the index; `OFFSET 10000` reads and throws away ten thousand rows.
- **Kill N+1 early.** The same query once per row in a loop is a plan problem at the application level: fetch with `JOIN`, `IN` batches or a per-request loader; count queries per request as a test assertion.
- **Refresh statistics and re-check after upgrades.** Run `ANALYZE` (SQLite), keep autovacuum and statistics healthy in PostgreSQL, and re-run plan tests after engine upgrades; plans change under you.

## Dependencies
Python 3.10+ and the standard library `sqlite3` for the runnable example. The same reading method applies to PostgreSQL and MySQL with their own `EXPLAIN` variants.

## Examples

The audit script `plan_audit.py`: builds 5 000 event rows, compares the plan before and after one composite index, and shows why a wrapped predicate still scans.

```python
import sqlite3

ROWS = 5000
QUERY = """
SELECT id, created_at FROM events
WHERE tenant_id = ? AND kind = ?
ORDER BY created_at DESC
LIMIT 20
"""


def seed(conn: sqlite3.Connection, rows: int = ROWS) -> None:
    conn.execute(
        "CREATE TABLE events (id INTEGER PRIMARY KEY, tenant_id INTEGER NOT NULL, kind TEXT NOT NULL, "
        "created_at TEXT NOT NULL, payload TEXT NOT NULL DEFAULT '')"
    )
    conn.executemany(
        "INSERT INTO events (tenant_id, kind, created_at) VALUES (?, ?, ?)",
        ((i % 50, ("login", "export", "purchase")[i % 3], f"2026-12-{1 + i % 28:02d}T{i % 24:02d}:00:00Z") for i in range(rows)),
    )


def plan(conn: sqlite3.Connection, sql: str, params: tuple = ()) -> list[str]:
    return [row[3] for row in conn.execute("EXPLAIN QUERY PLAN " + sql, params)]


def index_used(steps: list[str]) -> bool:
    """True only for an index seek; a full table scan or a full index scan does not count."""
    return any("SEARCH" in step and ("USING INDEX" in step or "USING COVERING INDEX" in step) for step in steps)


if __name__ == "__main__":
    conn = sqlite3.connect(":memory:")
    seed(conn)
    sample = (7, "login")
    before = plan(conn, QUERY, sample)
    print("before:", " | ".join(before), "| index used:", index_used(before))
    conn.execute("CREATE INDEX idx_events_tenant_kind_created ON events (tenant_id, kind, created_at)")
    after = plan(conn, QUERY, sample)
    print("after: ", " | ".join(after), "| index used:", index_used(after))
    wrapped = plan(conn, "SELECT id FROM events WHERE substr(kind, 1, 3) = 'log'")
    print("wrapped predicate:", " | ".join(wrapped), "| index used:", index_used(wrapped))
    ranged = plan(conn, "SELECT id FROM events WHERE tenant_id = ? AND created_at >= ? AND created_at < ?", (7, "2026-12-20", "2026-12-21"))
    print("range predicate:  ", " | ".join(ranged), "| index used:", index_used(ranged))
```

What it prints — the scan and temporary sort disappear after one composite index, while `substr(kind, …)` keeps a full index scan:

```text
before: SCAN events | USE TEMP B-TREE FOR ORDER BY | index used: False
after:  SEARCH events USING COVERING INDEX idx_events_tenant_kind_created (tenant_id=? AND kind=?) | index used: True
wrapped predicate: SCAN events USING COVERING INDEX idx_events_tenant_kind_created | index used: False
range predicate:   SEARCH events USING COVERING INDEX idx_events_tenant_kind_created (tenant_id=?) | index used: True
```

How to read the nodes you will meet:

```text
SQLite EXPLAIN QUERY PLAN          meaning                                    action
SCAN table                         full table scan                            index a selective predicate or accept it for small tables
SEARCH table USING INDEX           index seek, then table lookup              good; check the index matches the predicate
SEARCH table USING COVERING INDEX  seek answered from the index alone         best for hot read paths: no table lookup
SCAN table USING COVERING INDEX    full index scan                            usually still wrong: predicate not sargable or not selective
USE TEMP B-TREE FOR ORDER BY       sort after reading rows                    index equality columns first, then the sort column
PostgreSQL Seq Scan                full scan                                  check rows removed by filter and table size
PostgreSQL Index Scan / Bitmap     index access                               compare estimated rows with actual rows (ANALYZE, BUFFERS)
MySQL type ALL / index / range / ref                                          aim for const, eq_ref, ref, range; rows shows the estimate
```

Index design rules behind the example:

```text
1. Equality columns first, then range or sort columns: (tenant_id, kind, created_at) serves WHERE tenant_id = ? AND kind = ? ORDER BY created_at DESC.
2. Keep predicates on the bare column: created_at >= ? AND created_at < ? instead of date(created_at) = ?; substr(kind, 1, 3) defeats the index.
3. Cover hot reads: include every selected column in the index (INCLUDE in PostgreSQL) so the plan says COVERING INDEX.
4. Prefer partial indexes for a hot subset: CREATE INDEX ... ON events (created_at) WHERE kind = 'purchase'.
5. One index per access path, not per column: each index costs writes and storage; drop unused ones.
6. Page with keyset (created_at, id) < (?, ?) instead of OFFSET; OFFSET still reads and discards rows.
7. Assert the plan in tests: index_used(plan(...)) must stay True so a dropped index fails CI.
```

## Step-by-Step
1. Capture the slow query with its real parameters and the table sizes; run the engine's `EXPLAIN` variant on production-like data.
2. Read the plan from the innermost node: find every `SCAN`, temporary sort or large row estimate and note which predicate or sort it comes from.
3. Rewrite non-sargable predicates (functions or casts on the column) into range conditions on the bare column.
4. Add one composite index: equality columns first, then the range or sort column; select only the columns the index can cover.
5. Re-run `EXPLAIN`: the expected node is `SEARCH … USING [COVERING] INDEX` and no `USE TEMP B-TREE FOR ORDER BY` for the listing query.
6. Measure elapsed time before and after on the same data set, and check that write latency and index size are acceptable.
7. Add a plan assertion to the test suite and review other queries that share the table for the same missing index.

## Validation
- `python plan_audit.py` prints the `before` line with `SCAN events` and `USE TEMP B-TREE FOR ORDER BY` (`index used: False`), the `after` line with `USING COVERING INDEX` (`index used: True`), a wrapped `substr` predicate that is still not an index seek (`False`) and a range predicate that uses the index (`True`).
- `index_used` returns `False` for a full table scan and for `SCAN … USING COVERING INDEX` (a full index scan) and `True` only for `SEARCH … USING INDEX` or `USING COVERING INDEX`.
- The plan example runs in memory on 5 000 rows and proves plan shape, not latency; production validation compares elapsed time and buffer reads on real data volumes.
- A plan assertion in the test suite fails if the composite index is dropped or its column order changes.

## Troubleshooting
- The plan still says `SCAN` after adding an index: the predicate uses a function, a different column order or an implicit cast, or the optimizer decides the filter is not selective enough; rewrite the predicate or make the index match equality columns first.
- `USE TEMP B-TREE FOR ORDER BY` remains: the index's leading columns do not match equality predicates plus the sort direction, or the query sorts by an expression or another column.
- PostgreSQL shows an index scan but rows estimates are far from actual rows: run `ANALYZE`, check correlated columns and consider extended statistics.
- A query is fast in tests and slow in production: test tables are tiny; seed realistic volumes and run `ANALYZE`, then re-check the plan.
- `SELECT *` prevents a covering index: list the columns the caller really needs; fewer columns mean more covering opportunities and smaller payloads.
- Pagination gets slower on later pages: replace `OFFSET` with keyset pagination on `(created_at, id)` and add a tie-breaker column so rows are never skipped or repeated.
- Write latency rose after adding indexes: drop unused or duplicate indexes; every index pays on insert, update and delete.

## Primary Sources
- [SQLite: EXPLAIN QUERY PLAN](https://sqlite.org/eqp.html) · [SQLite: query optimizer overview](https://www.sqlite.org/optoverview.html) · [SQLite: CREATE INDEX](https://www.sqlite.org/lang_createindex.html) · [SQLite: EXPLAIN](https://www.sqlite.org/lang_explain.html)
- [PostgreSQL: using EXPLAIN](https://www.postgresql.org/docs/current/using-explain.html) · [PostgreSQL: indexes](https://www.postgresql.org/docs/current/indexes.html) · [MySQL: EXPLAIN output](https://dev.mysql.com/doc/refman/8.0/en/explain.html)
- [Use The Index, Luke: SQL indexing and query performance](https://use-the-index-luke.com/)
