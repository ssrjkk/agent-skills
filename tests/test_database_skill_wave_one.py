from __future__ import annotations

import re
import sqlite3
from collections.abc import Iterator
from contextlib import closing
from pathlib import Path

import pytest

_SKILLS = Path(__file__).resolve().parents[1] / ".claude" / "skills" / "database"


@pytest.mark.parametrize(
    "slug",
    ["clickhouse", "mongodb", "mysql", "postgresql", "prisma-orm", "vector-databases"],
)
def test_bilingual_database_example_links_resolve(slug: str) -> None:
    folder = _SKILLS / slug
    versions: set[str] = set()
    examples: list[set[str]] = []
    for filename in ("SKILL.md", "SKILL.ru.md"):
        contents = (folder / filename).read_text(encoding="utf-8")
        match = re.search(r"^version: (.+)$", contents, re.MULTILINE)
        assert match is not None
        versions.add(match[1])
        paths = set(re.findall(r"\]\(\./(examples/[^)]+)\)", contents))
        assert paths
        assert all((folder / path).is_file() for path in paths)
        examples.append(paths)
    assert len(versions) == 1
    assert examples[0] == examples[1]


@pytest.fixture
def prisma_sqlite() -> Iterator[sqlite3.Connection]:
    migrations = _SKILLS / "prisma-orm" / "examples" / "migrations"
    with closing(sqlite3.connect(":memory:")) as db:
        db.execute("PRAGMA foreign_keys=ON")
        for script in sorted(migrations.glob("*/migration.sql")):
            db.executescript(script.read_text(encoding="utf-8"))
        yield db


def test_prisma_example_migration_enforces_relational_invariants(
    prisma_sqlite: sqlite3.Connection,
) -> None:
    db = prisma_sqlite
    db.execute("INSERT INTO User (id, email) VALUES (1, 'reader@example.test')")
    with pytest.raises(sqlite3.IntegrityError, match="UNIQUE"):
        db.execute("INSERT INTO User (email) VALUES ('reader@example.test')")
    with pytest.raises(sqlite3.IntegrityError, match="FOREIGN KEY"):
        db.execute("INSERT INTO Post (title, authorId) VALUES ('Orphan', 99)")
    db.execute("INSERT INTO Post (title, authorId) VALUES ('A post', 1)")
    db.execute("DELETE FROM User WHERE id = 1")
    assert db.execute("SELECT count(*) FROM Post").fetchone() == (0,)
