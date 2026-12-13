"""Small offline demonstration for Part V of the backend roadmap.

SQLite and an in-memory list stand in for storage and a transport. This is
not a production Kafka client or a test of a distributed transaction.
"""
import sqlite3

import pytest


def test_outbox_rollback_then_relay_retry_and_consumer_dedup() -> None:
    with sqlite3.connect(":memory:") as db:
        db.executescript("""
            CREATE TABLE orders(id TEXT PRIMARY KEY);
            CREATE TABLE outbox(event_id TEXT PRIMARY KEY, order_id TEXT NOT NULL, sent INT NOT NULL DEFAULT 0);
            CREATE TABLE processed(event_id TEXT PRIMARY KEY);
            CREATE TABLE projection(order_id TEXT PRIMARY KEY, applied INT NOT NULL);
        """)
        event = ("order-1.created.v1", "order-1")

        def place_order(*, fail: bool) -> None:
            with db:
                db.execute("INSERT INTO orders VALUES (?)", (event[1],))
                db.execute("INSERT INTO outbox(event_id, order_id) VALUES (?,?)", event)
                if fail:
                    raise RuntimeError("order transaction interrupted")

        with pytest.raises(RuntimeError, match="order transaction interrupted"):
            place_order(fail=True)
        assert db.execute("SELECT COUNT(*) FROM orders").fetchone() == (0,)
        assert db.execute("SELECT COUNT(*) FROM outbox").fetchone() == (0,)

        place_order(fail=False)
        assert db.execute("SELECT id FROM orders").fetchone() == (event[1],)
        delivery: list[tuple[str, str]] = []

        def relay(*, fail: bool) -> None:
            row = db.execute("SELECT event_id, order_id FROM outbox WHERE sent=0").fetchone()
            if row is None:
                return
            delivery.append((row[0], row[1]))  # transport accepted the event
            if fail:
                raise RuntimeError("relay interrupted before saving the acknowledgement")
            with db:
                db.execute("UPDATE outbox SET sent=1 WHERE event_id=?", (row[0],))

        with pytest.raises(RuntimeError, match="before saving the acknowledgement"):
            relay(fail=True)
        assert db.execute("SELECT sent FROM outbox").fetchone() == (0,)
        relay(fail=False)
        relay(fail=False)  # acknowledged outbox row is not sent again
        assert delivery == [event, event]

        for event_id, order_id in delivery:
            with db:  # dedup record and projection are committed together
                seen = db.execute("INSERT OR IGNORE INTO processed VALUES (?)", (event_id,))
                if seen.rowcount == 1:
                    db.execute("""
                        INSERT INTO projection VALUES (?, 1)
                        ON CONFLICT(order_id) DO UPDATE SET applied = applied + 1
                    """, (order_id,))

        assert db.execute("SELECT event_id FROM processed").fetchall() == [(event[0],)]
        assert db.execute("SELECT order_id, applied FROM projection").fetchall() == [(event[1], 1)]
