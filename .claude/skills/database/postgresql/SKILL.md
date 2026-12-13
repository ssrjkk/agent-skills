---
name: postgresql
description: "Use PostgreSQL for relational data with integrity constraints, cross-table transactions and richer querying. The exercise needs no extensions."
category: database
tags: [postgresql, sql, database, indexing, transactions, migrations, relational]
models: [sonnet, opus, gpt-6, gemini-3, glm-5]
created: 2026-09-20
author: ssrjkk
version: 1.1.0
updated: 2026-12-13
---
# PostgreSQL

## Quick Start

Run with PostgreSQL 17 or 18 and a scratch database where the role has `TEMP` privileges. `-X` skips user startup config; `ON_ERROR_STOP` turns failed assertions into a failing exit status.

```bash
psql -X -v ON_ERROR_STOP=1 -h 127.0.0.1 -U skill_user -d skill_audit -f examples/orders.sql
```

## When to Use

Use PostgreSQL for relational data with integrity constraints, cross-table transactions and richer querying. The exercise needs no extensions.

## Step-by-Step

1. Use declarative constraints for invariants; favor normalized data for frequently updated entities. Use `timestamptz` for instants and store integer cents for this example.

2. Design a B-tree around common equality predicates and sort order. Use GIN for selected JSONB containment or search operators and BRIN for physically correlated large tables; benchmark against the actual operators and workload.

3. Add an explicit tiebreaker when sorting by timestamp. For deep pages use keyset pagination and verify ordering under concurrent writes rather than assuming offset pages stay stable.

4. Review migration locks and compatibility between deployed app versions. `CREATE INDEX CONCURRENTLY` cannot run in a transaction block; handle incomplete/invalid indexes after failure before retrying.

5. Remember `EXPLAIN ANALYZE` executes the query; do not run it on production-changing statements as if it were free. Read actual/estimated rows, loops and buffer statistics together.

## Examples

[Runnable fixture](./examples/orders.sql)

The fixture also includes this plan inspection:

```sql
EXPLAIN (ANALYZE, BUFFERS)
SELECT id, total_cents FROM skill_orders
WHERE account_id = 1 ORDER BY created_at DESC, id DESC LIMIT 20;
```

## Validation

The fixture checks account 1 returns 700 then 250, rejects negative cents and rolls back. Expect two rows in the plan; a sequential scan on three rows is acceptable.

The SQL fixture was executed by PostgreSQL 17.5 in PGlite 0.4.3. That validates SQL and assertions, not psql networking, auth, concurrency or server tuning.

## Troubleshooting

If estimates are poor, refresh statistics and try representative data before forcing a plan. Reserve role-specific timeouts and connection budget. Back up and test restore rather than relying on replica availability.

## Sources

- [EXPLAIN](https://www.postgresql.org/docs/18/using-explain.html)
- [Multicolumn indexes](https://www.postgresql.org/docs/18/indexes-multicolumn.html)
- [CREATE INDEX](https://www.postgresql.org/docs/18/sql-createindex.html)
