"""Run the query-plan audit on SQLite and check how plan nodes are classified."""

from __future__ import annotations

import re
import runpy
import subprocess
import sys
from pathlib import Path

SKILL = Path(__file__).resolve().parents[1] / ".claude/skills/database/query-plans"
FENCE = re.compile(r"(?m)^\x60\x60\x60(\w+)\n([\s\S]*?)^\x60\x60\x60$")


def _fences(edition: str) -> list[tuple[str, str]]:
    return FENCE.findall((SKILL / edition).read_text(encoding="utf-8"))


def _blocks() -> dict[str, object]:
    english = _fences("SKILL.md")
    texts = [source for language, source in english if language == "text"]
    return {
        "python": next(source for language, source in english if language == "python"),
        "output": texts[0],
        "nodes": texts[1],
        "rules": texts[2],
    }


def test_both_editions_share_identical_code_blocks() -> None:
    english = _fences("SKILL.md")
    assert english == _fences("SKILL.ru.md")
    assert [language for language, _ in english] == ["python", "text", "text", "text"]


def test_audit_prints_the_documented_plans(tmp_path: Path) -> None:
    script = tmp_path / "plan_audit.py"
    script.write_text(str(_blocks()["python"]), encoding="utf-8")
    run = subprocess.run([sys.executable, str(script)], cwd=tmp_path, capture_output=True, text=True, timeout=60, check=False)
    assert run.returncode == 0 and run.stderr == ""
    assert run.stdout.strip() == str(_blocks()["output"]).strip()
    lines = run.stdout.splitlines()
    assert lines[0].startswith("before: SCAN events | USE TEMP B-TREE FOR ORDER BY | index used: False")
    assert lines[1].startswith("after:  SEARCH events USING COVERING INDEX idx_events_tenant_kind_created") and lines[1].endswith("index used: True")
    assert "wrapped predicate: SCAN events USING COVERING INDEX" in lines[2] and lines[2].endswith("index used: False")
    assert "range predicate:" in lines[3] and lines[3].endswith("index used: True")


def test_index_used_only_accepts_seeks(tmp_path: Path) -> None:
    script = tmp_path / "plan_audit.py"
    script.write_text(str(_blocks()["python"]), encoding="utf-8")
    module = runpy.run_path(str(script))
    index_used, plan, seed = module["index_used"], module["plan"], module["seed"]
    assert index_used(["SCAN events"]) is False
    assert index_used(["SCAN events USING COVERING INDEX idx"]) is False
    assert index_used(["SEARCH events USING INDEX idx (tenant_id=?)"]) is True
    assert index_used(["SEARCH events USING COVERING INDEX idx (tenant_id=? AND kind=?)"]) is True
    assert index_used(["SEARCH events USING AUTOMATIC COVERING INDEX"]) is False

    import sqlite3

    conn = sqlite3.connect(":memory:")
    seed(conn, rows=300)
    unindexed = plan(conn, "SELECT id FROM events WHERE kind = ?", ("login",))
    assert index_used(unindexed) is False
    conn.execute("CREATE INDEX idx_events_kind ON events (kind)")
    indexed = plan(conn, "SELECT id FROM events WHERE kind = ?", ("login",))
    assert index_used(indexed) is True


def test_cheat_sheet_and_rules_cover_the_example() -> None:
    blocks = _blocks()
    nodes, rules = str(blocks["nodes"]), str(blocks["rules"])
    for needle in ("SCAN table", "SEARCH table USING INDEX", "SEARCH table USING COVERING INDEX", "USE TEMP B-TREE FOR ORDER BY", "Seq Scan"):
        assert needle in nodes, needle
    for needle in ("Equality columns first", "bare column", "COVERING INDEX", "Partial", "keyset", "Assert the plan in tests"):
        assert needle.lower() in rules.lower(), needle
