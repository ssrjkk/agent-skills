---
name: schema-migrations
description: "Ship database schema migrations safely with expand/contract phases, a recorded version table, batched backfills and a rollback drill that runs on SQLite."
category: database
tags: [database, migrations, schema, sqlite, sql, zero-downtime, backfill, deploy]
models: [sonnet, opus, gpt-6, gemini-3, glm-5]
version: 1.0.0
created: 2026-12-21
updated: 2026-12-21
author: ssrjkk
---

# Schema Migrations

> A migration is a deploy, not a script: it runs while the old and the new code are both live, on data you cannot see, with no second chance at the same lock.

## Quick Start
1. Name the change and split it into expand (add alongside), migrate (backfill in batches) and contract (remove the old shape) phases.
2. Save `migrate.py` from Examples next to `0001…`, `0002…` entries; each entry runs in its own transaction and is recorded in `schema_migrations`.
3. Run it twice: the second run must report `applied: none`; rehearse a failed migration on a copy to confirm the transaction rolls back.

## When to Use
- When adding a column, index, constraint or table to a database that is already serving traffic.
- When a change requires backfilling rows, renaming a column or tightening a constraint.
- When a migration framework exists but nobody has rehearsed a failure, a rollback or a second run.
- For ORM-specific migration commands see `database/prisma-orm`; for query-level design see `database/postgresql`, `database/mysql` or `database/sqlite`.

## Best Practices
- **Migrations are append-only.** Never edit or reorder an applied migration; add a new one. Use ordered names (`0001_create_accounts`) or timestamps and keep one logical change per file.
- **Two deploys, three phases.** Expand: add the new nullable column, table or index while old code ignores it. Migrate: backfill and dual-write. Contract: remove the old reads, then the old column or table in a later deploy. Never pair a destructive change with the code that stops using the old shape in the same release.
- **Backfill in bounded batches.** `UPDATE … WHERE new IS NULL LIMIT 1000` (or keyset pagination), commit per batch, throttle and make it resumable; never run one unbounded `UPDATE` on a large table inside a held transaction.
- **Respect locks and DDL rules.** Set `lock_timeout` and `statement_timeout` in PostgreSQL before DDL, create indexes with `CREATE INDEX CONCURRENTLY` outside a transaction, and know that MySQL DDL is not transactional while SQLite and PostgreSQL DDL are.
- **Record applied versions.** A `schema_migrations` table with the migration name and timestamp makes runs idempotent and auditable; the runner skips what is already applied and applies the rest in order.
- **Failure is part of the test.** Rehearse a failing statement on a copy: the migration must roll back completely, keep the previous version recorded and leave no half-created objects.
- **Verify after deploy.** Check applied versions, row counts, null counts and constraint presence; alert on failures instead of reading logs after the incident.
- **Protect data.** Do not copy personal data into scripts or logs; destructive migrations need a verified backup and a restore drill, and rollback is a forward fix or a restore, not an edited migration.

## Dependencies
Python 3.10+ and the standard library `sqlite3` for the runnable example. Production rules apply equally to PostgreSQL and MySQL, whose DDL details differ from SQLite.

## Examples

The three phases for a new `display_name` column and a plan constraint:

```text
Phase 1 expand   add display_name as a nullable column; old code keeps working
                 deploy the code that writes display_name alongside the old source
Phase 2 migrate  backfill display_name in batches (WHERE display_name IS NULL)
                 verify null counts; switch reads to display_name
Phase 3 contract create the new table/constraint, copy rows, drop and rename in a later deploy
                 remove the old writes first; keep the previous app version compatible
Never combine phase 3 with the release that stops writing the old column.
```

`migrate.py`: one transaction per migration, a recorded version table, idempotent re-runs and a rollback on failure.

```python
import sqlite3
import sys

MIGRATIONS = (
    ("0001_create_accounts", (
        "CREATE TABLE accounts (id INTEGER PRIMARY KEY, email TEXT NOT NULL, plan TEXT NOT NULL DEFAULT 'free')",
        "CREATE UNIQUE INDEX accounts_email ON accounts (email)",
    )),
    ("0002_add_display_name", (
        "ALTER TABLE accounts ADD COLUMN display_name TEXT",
        "UPDATE accounts SET display_name = substr(email, 1, instr(email, '@') - 1) WHERE display_name IS NULL",
    )),
    ("0003_plan_check", (
        "CREATE TABLE accounts_new (id INTEGER PRIMARY KEY, email TEXT NOT NULL, display_name TEXT, "
        "plan TEXT NOT NULL DEFAULT 'free' CHECK (plan IN ('free', 'team', 'business')))",
        "INSERT INTO accounts_new (id, email, display_name, plan) SELECT id, email, display_name, plan FROM accounts",
        "DROP TABLE accounts",
        "ALTER TABLE accounts_new RENAME TO accounts",
        "CREATE UNIQUE INDEX accounts_email ON accounts (email)",
    )),
)


def applied(conn: sqlite3.Connection) -> set[str]:
    conn.execute("CREATE TABLE IF NOT EXISTS schema_migrations (name TEXT PRIMARY KEY, applied_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP)")
    return {row[0] for row in conn.execute("SELECT name FROM schema_migrations")}


def apply(conn: sqlite3.Connection, migrations=MIGRATIONS) -> list[str]:
    """Apply pending migrations in order, one transaction per migration; return the names applied now."""
    done: list[str] = []
    for name, statements in migrations:
        if name in applied(conn):
            continue
        try:
            conn.execute("BEGIN")
            for statement in statements:
                conn.execute(statement)
            conn.execute("INSERT INTO schema_migrations (name) VALUES (?)", (name,))
            conn.commit()
        except sqlite3.Error:
            conn.rollback()
            raise
        done.append(name)
    return done


def pending(conn: sqlite3.Connection, migrations=MIGRATIONS) -> list[str]:
    done = applied(conn)
    return [name for name, _ in migrations if name not in done]


if __name__ == "__main__":
    connection = sqlite3.connect(sys.argv[1], isolation_level=None)
    try:
        ran = apply(connection)
        left = pending(connection)
        print(f"applied: {', '.join(ran) if ran else 'none'}")
        print(f"pending: {', '.join(left) if left else 'none'}")
    finally:
        connection.close()
```

A rehearsal script, `check_migrate.py`: expands first, inserts a legacy row, backfills it, then runs the second migration twice to prove idempotency and the constraint.

```python
import sqlite3

import migrate

connection = sqlite3.connect(":memory:", isolation_level=None)
print(migrate.apply(connection, migrate.MIGRATIONS[:1]))  # ['0001_create_accounts']
connection.execute("INSERT INTO accounts (email, plan) VALUES ('ada@example.org', 'team')")
print(migrate.apply(connection))    # ['0002_add_display_name', '0003_plan_check']: backfill, then the contract step
print(migrate.apply(connection))    # [] on the second run: applied migrations are skipped
print(migrate.pending(connection))  # []
print(connection.execute("SELECT email, display_name, plan FROM accounts").fetchall())  # [('ada@example.org', 'ada', 'team')]
try:
    connection.execute("INSERT INTO accounts (email, plan) VALUES ('bad@example.org', 'platinum')")
except sqlite3.IntegrityError as error:
    print("check constraint:", error)
```

The review checklist before a production run:

```text
1. Is the migration append-only and one logical change?
2. Does the old app version still work after this migration (expand phase)?
3. Is the backfill batched, resumable, idempotent and throttled?
4. Are lock and statement timeouts set, and is the index built concurrently where required?
5. Has a failing statement been rehearsed on a copy, with a full rollback?
6. Is the destructive step in a separate deploy, after the old writes are gone?
7. Is there a backup, a restore drill and a forward-fix plan?
8. After deploy: versions, row counts, null counts and constraints verified?
```

## Step-by-Step
1. Write the target schema and the data rules; decide the expand, migrate and contract steps and which deploy carries each.
2. Create the migration entries with ordered names, one logical change per entry and no edits to history.
3. Add the version table and runner; ensure each migration runs in its own transaction and a failure rolls back completely.
4. Rehearse on a copy with production-like volumes: run twice for idempotency, then inject a failing statement and verify the rollback.
5. Deploy the expand migration; ship code that writes both shapes and keep the old reads.
6. Run the backfill in batches with progress logging; verify null counts and data checks before switching reads.
7. Ship the contract migration in a later deploy; remove old code first, then drop the old column or table.
8. Verify applied versions, counts and constraints in production and keep a forward-fix or restore path ready.

## Validation
- `python migrate.py app.db` prints `applied: 0001_create_accounts, 0002_add_display_name, 0003_plan_check` and `pending: none`; the second run prints `applied: none` and `pending: none`.
- `check_migrate.py` backfills a legacy row (`display_name` becomes `ada`), applies the contract step, rejects a `platinum` plan with a check constraint and exits 0.
- A deliberately failing migration leaves no partially created objects: after the error, only the previously applied table and `schema_migrations` remain and the broken migration is still pending.
- The example proves transaction and runner mechanics on SQLite; the lock, index and DDL guidance for production databases is not exercised by it and must be tested on a staging copy.

## Troubleshooting
- A migration hangs on a large table: an unbounded `UPDATE` or a blocking index build holds locks; cancel, add batching and build indexes concurrently.
- The second run fails: the runner is not idempotent — check that applied versions are recorded before commit and that the table name matches exactly.
- Data is half-migrated after a crash: a database with non-transactional DDL needs small steps, checkpoints and idempotent statements; verify counts before continuing.
- The old app version breaks after the migration: the change was not backward compatible; move the destructive part to a later deploy and keep the old shape until the old version is gone.
- A check constraint fails during contract: legacy rows violate the rule; clean or quarantine them in the migrate phase before tightening the constraint.
- Rollback seems impossible after a destructive change: that is why it is a separate deploy with a verified backup; roll forward with a new migration and restore only as a last resort.

## Primary Sources
- [Martin Fowler: Parallel Change (expand/contract)](https://martinfowler.com/bliki/ParallelChange.html) · [Refactoring databases](https://martinfowler.com/articles/evodb.html)
- [PostgreSQL: ALTER TABLE](https://www.postgresql.org/docs/current/sql-altertable.html) · [PostgreSQL: CREATE INDEX and CONCURRENTLY](https://www.postgresql.org/docs/current/sql-createindex.html) · [PostgreSQL: lock and statement timeouts](https://www.postgresql.org/docs/current/runtime-config-client.html#GUC-LOCK-TIMEOUT)
- [SQLite: ALTER TABLE](https://sqlite.org/lang_altertable.html) · [SQLite: transaction](https://sqlite.org/lang_transaction.html) · [MySQL: atomic DDL](https://dev.mysql.com/doc/refman/8.0/en/atomic-ddl.html)
- [Flyway documentation](https://documentation.red-gate.com/flyway) · [Python sqlite3 transaction control](https://docs.python.org/3/library/sqlite3.html#transaction-control)
