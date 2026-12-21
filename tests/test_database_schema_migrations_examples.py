"""Run the SQLite migration runner: apply, idempotent rerun, backfill and rollback."""

from __future__ import annotations

import re
import runpy
import sqlite3
import subprocess
import sys
from pathlib import Path

SKILL = Path(__file__).resolve().parents[1] / ".claude/skills/database/schema-migrations"
FENCE = re.compile(r"(?m)^\x60\x60\x60(\w+)\n([\s\S]*?)^\x60\x60\x60$")


def _fences(edition: str) -> list[tuple[str, str]]:
    return FENCE.findall((SKILL / edition).read_text(encoding="utf-8"))


def _blocks() -> dict[str, str]:
    english = _fences("SKILL.md")
    texts = [source for language, source in english if language == "text"]
    pythons = [source for language, source in english if language == "python"]
    return {"phases": texts[0], "runner": pythons[0], "rehearsal": pythons[1], "checklist": texts[1]}


def _workspace(tmp_path: Path) -> Path:
    blocks = _blocks()
    work = tmp_path / "db"
    work.mkdir()
    (work / "migrate.py").write_text(blocks["runner"], encoding="utf-8")
    (work / "check_migrate.py").write_text(blocks["rehearsal"], encoding="utf-8")
    return work


def test_both_editions_share_identical_code_blocks() -> None:
    english = _fences("SKILL.md")
    assert english == _fences("SKILL.ru.md")
    assert [language for language, _ in english] == ["text", "python", "python", "text"]


def test_cli_applies_once_and_is_idempotent_on_rerun(tmp_path: Path) -> None:
    work = _workspace(tmp_path)
    first = subprocess.run([sys.executable, "migrate.py", "app.db"], cwd=work, capture_output=True, text=True, timeout=60, check=False)
    assert first.returncode == 0, first.stderr
    assert first.stdout.splitlines() == [
        "applied: 0001_create_accounts, 0002_add_display_name, 0003_plan_check",
        "pending: none",
    ]
    second = subprocess.run([sys.executable, "migrate.py", "app.db"], cwd=work, capture_output=True, text=True, timeout=60, check=False)
    assert second.returncode == 0
    assert second.stdout.splitlines() == ["applied: none", "pending: none"]
    with sqlite3.connect(work / "app.db") as connection:
        versions = [row[0] for row in connection.execute("SELECT name FROM schema_migrations ORDER BY name")]
    assert versions == ["0001_create_accounts", "0002_add_display_name", "0003_plan_check"]


def test_rehearsal_backfills_a_legacy_row_and_enforces_the_check_constraint(tmp_path: Path) -> None:
    work = _workspace(tmp_path)
    run = subprocess.run([sys.executable, "check_migrate.py"], cwd=work, capture_output=True, text=True, timeout=60, check=False)
    assert run.returncode == 0, run.stderr
    assert run.stdout.splitlines() == [
        "['0001_create_accounts']",
        "['0002_add_display_name', '0003_plan_check']",
        "[]",
        "[]",
        "[('ada@example.org', 'ada', 'team')]",
        "check constraint: CHECK constraint failed: plan IN ('free', 'team', 'business')",
    ]


def test_failed_migration_rolls_back_completely_and_stays_pending(tmp_path: Path) -> None:
    work = _workspace(tmp_path)
    module = runpy.run_path(str(work / "migrate.py"))
    connection = sqlite3.connect(":memory:", isolation_level=None)
    broken = (
        ("0001_ok", ("CREATE TABLE keep (id INTEGER)",)),
        ("0002_bad", ("CREATE TABLE gone (id INTEGER)", "INSERT INTO missing VALUES (1)")),
    )
    try:
        module["apply"](connection, broken)
    except sqlite3.OperationalError:
        pass
    else:
        raise AssertionError("the broken migration should raise")
    tables = [row[0] for row in connection.execute("SELECT name FROM sqlite_master WHERE type = 'table' ORDER BY name")]
    assert tables == ["keep", "schema_migrations"]
    assert sorted(module["applied"](connection)) == ["0001_ok"]
    assert module["pending"](connection, broken) == ["0002_bad"]
    assert module["apply"](connection, broken[:1]) == []
    connection.close()


def test_phase_table_and_checklist_cover_expand_migrate_contract() -> None:
    blocks = _blocks()
    for needle in ("Phase 1 expand", "Phase 2 migrate", "Phase 3 contract", "WHERE display_name IS NULL", "Never combine phase 3"):
        assert needle in blocks["phases"], needle
    for line in ("append-only", "old app version", "batched, resumable", "lock and statement timeouts", "rollback", "separate deploy", "backup"):
        assert line in blocks["checklist"], line
