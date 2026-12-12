"""Opt-in local checkpoints and numeric analytics. No default path or telemetry."""
from __future__ import annotations

import json
import os
import sqlite3
from contextlib import closing
from dataclasses import asdict, dataclass
from pathlib import Path

from .metrics import Measure, Observation


@dataclass(frozen=True)
class Checkpoint:
    goal: str
    decisions: tuple[str, ...] = ()
    next_steps: tuple[str, ...] = ()
    references: tuple[str, ...] = ()


class LocalState:
    """Caller supplies a trusted private directory. Never store transcript or tool logs."""

    def __init__(self, directory: Path) -> None:
        directory.mkdir(mode=0o700, parents=True, exist_ok=True)
        directory = directory.resolve(strict=True)
        self.path = directory / "margins.sqlite3"
        if self.path.is_symlink():
            raise ValueError("state database must not be a symlink")
        fd = os.open(self.path, os.O_CREAT | os.O_RDWR | getattr(os, "O_NOFOLLOW", 0), 0o600)
        os.close(fd)
        with closing(self._connect()) as db, db:
            db.executescript("""
                CREATE TABLE IF NOT EXISTS checkpoints (session TEXT PRIMARY KEY, body TEXT NOT NULL);
                CREATE TABLE IF NOT EXISTS observations (
                    id INTEGER PRIMARY KEY, scope TEXT NOT NULL, body TEXT NOT NULL
                );
                CREATE INDEX IF NOT EXISTS observations_scope_id ON observations(scope, id);
            """)

    def _connect(self) -> sqlite3.Connection:
        return sqlite3.connect(self.path)

    def save(self, session: str, checkpoint: Checkpoint) -> None:
        body = json.dumps(asdict(checkpoint), ensure_ascii=False)
        if not session or len(session) > 256 or len(body.encode()) > 32_768:
            raise ValueError("invalid checkpoint size or session")
        with closing(self._connect()) as db, db:
            db.execute("INSERT OR REPLACE INTO checkpoints VALUES (?, ?)", (session, body))

    def load(self, session: str) -> Checkpoint | None:
        with closing(self._connect()) as db:
            row = db.execute("SELECT body FROM checkpoints WHERE session=?", (session,)).fetchone()
        if row is None:
            return None
        data = json.loads(row[0])
        return Checkpoint(data["goal"], tuple(data["decisions"]), tuple(data["next_steps"]), tuple(data["references"]))

    def forget(self, session: str) -> None:
        with closing(self._connect()) as db, db:
            db.execute("DELETE FROM checkpoints WHERE session=?", (session,))

    def record(self, observation: Observation) -> None:
        if not observation.scope or len(observation.scope) > 256:
            raise ValueError("invalid measurement scope")
        body = json.dumps(asdict(observation), allow_nan=False)
        with closing(self._connect()) as db, db:
            db.execute("INSERT INTO observations(scope, body) VALUES (?, ?)", (observation.scope, body))
            db.execute("""DELETE FROM observations WHERE scope=? AND id NOT IN
                       (SELECT id FROM observations WHERE scope=? ORDER BY id DESC LIMIT 32)""",
                       (observation.scope, observation.scope))

    def observations(self, scope: str) -> tuple[Observation, ...]:
        with closing(self._connect()) as db:
            rows = db.execute("SELECT body FROM observations WHERE scope=? ORDER BY id", (scope,)).fetchall()
        parsed = (json.loads(row[0]) for row in rows)
        return tuple(Observation(scope, Measure(**d["baseline"]), Measure(**d["optimized"])) for d in parsed)

    def clear_observations(self, scope: str) -> None:
        with closing(self._connect()) as db, db:
            db.execute("DELETE FROM observations WHERE scope=?", (scope,))
