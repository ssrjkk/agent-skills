"""Control example in guide 19: local replay, not a broker benchmark."""
import sqlite3


def test_late_replayed_partition_reconciles_to_the_reference() -> None:
    orders = [("A", 150), ("A", 150), ("B", 50), (None, 70)]
    with sqlite3.connect(":memory:") as db:
        db.execute("CREATE TABLE events(id TEXT PRIMARY KEY NOT NULL, cents INTEGER NOT NULL)")
        db.execute("CREATE TABLE invalid(source_offset INTEGER PRIMARY KEY, reason TEXT NOT NULL)")
        for _ in range(2):
            with db:
                for offset, (key, amount) in enumerate(orders):
                    if key is None:
                        db.execute("INSERT OR IGNORE INTO invalid VALUES (?, ?)", (offset, "missing_id"))
                        continue
                    db.execute("INSERT OR IGNORE INTO events VALUES (?, ?)", (key, amount))
                assert db.execute("SELECT count(*), sum(cents) FROM events").fetchone() == (2, 200)
                assert db.execute("SELECT count(*) FROM invalid").fetchone() == (1,)
        assert sum(amount for _, amount in orders) == 420
