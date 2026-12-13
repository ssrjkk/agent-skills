"""Synthetic local smoke checks for the two release rehearsal tracks."""
from __future__ import annotations

import json
import sqlite3
from contextlib import closing
from dataclasses import dataclass
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import Literal

Status = Literal["ok", "not-found", "refused"]


@dataclass(frozen=True)
class Reply:
    status: Status
    source_id: str | None


class Catalog:
    def __init__(self) -> None:
        self.reads = 0

    def read(self, identifier: str) -> str | None:
        self.reads += 1
        return {"garden": "record-01"}.get(identifier)


def agent_reply(verb: str, identifier: object, catalog: Catalog) -> Reply:
    """Stand-in dispatcher: no model, retrieval, or external calls."""
    if verb != "read" or not isinstance(identifier, str) or not identifier:
        return Reply("refused", None)
    source = catalog.read(identifier)
    return Reply("ok", source) if source is not None else Reply("not-found", None)


def recovery_restore(root: Path) -> tuple[tuple[int], ...]:
    database = root / "fixture.db"
    backup = root / "backup.db"
    restore_dir = root / "restore"
    restore_dir.mkdir()
    with closing(sqlite3.connect(database)) as db, closing(sqlite3.connect(backup)) as copy:
        with db:
            db.execute("CREATE TABLE items(id INTEGER PRIMARY KEY)")
            db.executemany("INSERT INTO items(id) VALUES (?)", [(101,), (102,)])
        db.backup(copy)
    with (
        closing(sqlite3.connect(backup)) as source,
        closing(sqlite3.connect(restore_dir / "restored.db")) as restored,
    ):
        source.backup(restored)
        return tuple(restored.execute("SELECT id FROM items ORDER BY id"))


def release_revision(checks: tuple[bool, ...]) -> str:
    # Acceptance threshold for the local fixture: all checks pass, never no evidence.
    return "candidate-02" if checks and all(checks) else "baseline-01"


def main() -> None:
    catalog = Catalog()
    results = {
        "agent-found-source": agent_reply("read", "garden", catalog) == Reply("ok", "record-01"),
        "agent-missing-source": agent_reply("read", "missing", catalog) == Reply("not-found", None),
        "agent-refused-type": agent_reply("read", 42, catalog) == Reply("refused", None),
        "agent-refused-operation": agent_reply("observe", "garden", catalog) == Reply("refused", None),
        "agent-adapter-reads": catalog.reads == 2,
        "release-pass-selects-candidate": release_revision((True, True)) == "candidate-02",
        "release-failure-reselects-baseline": release_revision((True, False)) == "baseline-01",
        "release-no-evidence-keeps-baseline": release_revision(()) == "baseline-01",
    }
    with TemporaryDirectory(prefix="conveyor-") as temp:
        results["web-sqlite-restore-ids"] = recovery_restore(Path(temp)) == ((101,), (102,))
    failed = [case for case, passed in results.items() if not passed]
    print(json.dumps({"passed": len(results) - len(failed), "total": len(results), "failed": failed}))
    if failed:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
