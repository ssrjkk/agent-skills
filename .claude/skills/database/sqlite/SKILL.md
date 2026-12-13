---
name: sqlite
description: "Use SQLite for embedded relational storage: schema, WAL mode, transactions, indexing, and performance. Use for local and mobile data layers."
category: database
tags: [sqlite, database, embedded, local-storage, wal, transactions]
models: [sonnet, opus, gpt-6, gemini-3, glm-5]
version: "1.1.0"
created: 2026-09-29
updated: 2026-12-13
author: ssrjkk
---
# SQLite

> Use SQLite for embedded relational storage with a single writer and explicit transaction boundaries.

## Quick Start
```bash
python --version
```

## When to Use
- Desktop, mobile, or local tools needing an embedded relational database.
- Prefer a server database for many writers across hosts or for shared storage.

## Best Practices
- WAL lets a reader see its committed snapshot while another connection writes. It does not allow multiple concurrent writers, and all participants must be on the same host.
- Enable foreign-key enforcement separately for every connection, before opening a transaction.
- Keep transactions short and bound the lock wait. A timeout does not guarantee a writer succeeds.
- WAL with synchronous=NORMAL can lose recent commits after power loss. Decide durability explicitly; do not enable it merely for speed.
- Do not copy just the main file while the database is live. Use the backup API, then verify the restored database.

## Dependencies
The sample needs Python 3.11+ and the SQLite library linked into that Python (3.37+ for STRICT tables). It creates a temporary database and closes the connections explicitly. A sqlite3 CLI is optional. The 3.37 minimum is for syntax, not a deployment recommendation. For actual WAL workloads use a vendor-maintained SQLite build with the WAL-reset fix (3.51.3+ or a documented backport).

```bash
python -c "import sqlite3; print(sqlite3.sqlite_version)"
```

## Examples
```python
import sqlite3
from contextlib import closing
from pathlib import Path
from tempfile import TemporaryDirectory

assert sqlite3.sqlite_version_info >= (3, 37)
with TemporaryDirectory() as d:
    path = Path(d) / "demo.db"
    with closing(sqlite3.connect(path, timeout=0.05)) as db:
        assert db.execute("PRAGMA journal_mode=WAL").fetchone() == ("wal",)
        db.execute("PRAGMA foreign_keys=ON")
        db.executescript("""
            CREATE TABLE projects(id INTEGER PRIMARY KEY) STRICT;
            CREATE TABLE tasks(
                id INTEGER PRIMARY KEY,
                project_id INTEGER NOT NULL REFERENCES projects(id),
                title TEXT NOT NULL
            ) STRICT;
            CREATE INDEX tasks_project ON tasks(project_id);
        """)
        with db:
            db.execute("INSERT INTO projects VALUES (1)")
            db.execute("INSERT INTO tasks VALUES (?, ?, ?)", (1, 1, "First"))
        try:
            with db:
                db.execute("UPDATE tasks SET title='Temporary' WHERE id=1")
                db.execute("INSERT INTO tasks VALUES (2, 9, 'Invalid')")
        except sqlite3.IntegrityError:
            pass
        else:
            raise AssertionError("expected foreign-key rejection")

        with closing(sqlite3.connect(path, timeout=0.05)) as reader:
            db.execute("BEGIN IMMEDIATE")
            try:
                db.execute("UPDATE tasks SET title='Uncommitted' WHERE id=1")
                assert reader.execute("SELECT title FROM tasks").fetchone() == ("First",)
                try:
                    reader.execute("UPDATE tasks SET title='Second writer' WHERE id=1")
                except sqlite3.OperationalError as exc:
                    assert exc.sqlite_errorcode == sqlite3.SQLITE_BUSY
                else:
                    raise AssertionError("expected single-writer contention")
            finally:
                db.rollback()

        with closing(sqlite3.connect(Path(d) / "backup.db")) as restored:
            db.backup(restored)
            assert restored.execute("PRAGMA integrity_check").fetchone() == ("ok",)
            assert restored.execute("SELECT title FROM tasks").fetchall() == [("First",)]
print("SQLite rollback, WAL visibility and backup verified")
```

```bash
python demo.py
```

## Step-by-Step
1. Check runtime versions.
2. Save the complete example as demo.py in an empty work directory.
3. Run it and read the expected results below.
4. Separate disposable lab assumptions from actual deployment requirements.

## Validation
Expect an integrity error on an orphan row, no partial changes after rollback, a committed reader snapshot during a write, SQLITE_BUSY for a competing writer, and intact data in the backup. This is not a capacity benchmark.

## Troubleshooting
- If WAL cannot be enabled, check that the database is a writable local file rather than in-memory or on a network filesystem.
- On lock contention, inspect outstanding transactions and retry only at a valid transaction boundary. Some BUSY conditions are not resolved by waiting.
- Inspect queries with EXPLAIN QUERY PLAN and verify that an index improves your actual workload.
- [WAL](https://sqlite.org/wal.html), [SQLite pragmas](https://sqlite.org/pragma.html), [Python sqlite3](https://docs.python.org/3/library/sqlite3.html).
