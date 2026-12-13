"""Run a disposable synthetic collection; never point this at production."""
from argparse import ArgumentParser
from datetime import datetime, timezone
from typing import Any
from uuid import uuid4

from pymongo import DESCENDING, MongoClient


def exercise(orders: Any) -> list[tuple[str, int]]:
    orders.create_index([("account_id", 1), ("created_at", DESCENDING), ("_id", DESCENDING)])
    orders.insert_many([
        {"_id": "a", "account_id": 1, "created_at": datetime(2025, 1, 1, tzinfo=timezone.utc), "cents": 250},
        {"_id": "b", "account_id": 1, "created_at": datetime(2025, 1, 2, tzinfo=timezone.utc), "cents": 700},
        {"_id": "c", "account_id": 2, "created_at": datetime(2025, 1, 3, tzinfo=timezone.utc), "cents": 900},
    ])
    cursor = orders.find({"account_id": 1}, {"cents": 1}).sort(
        [("created_at", DESCENDING), ("_id", DESCENDING)]
    ).limit(20)
    history = [(row["_id"], row["cents"]) for row in cursor]
    if history != [("b", 700), ("a", 250)]:
        raise AssertionError(f"unexpected history: {history}")
    return history


def main() -> None:
    parser = ArgumentParser()
    parser.add_argument("--mock", action="store_true")
    args = parser.parse_args()
    if args.mock:
        from mongomock import MongoClient as MockClient

        print(exercise(MockClient().skill_audit.orders))
        return
    with MongoClient("mongodb://127.0.0.1:27017", serverSelectionTimeoutMS=3000) as client:
        orders = client.skill_audit.get_collection(f"orders_{uuid4().hex}")
        try:
            print(exercise(orders))
        finally:
            orders.drop()


if __name__ == "__main__":
    main()
