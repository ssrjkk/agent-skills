"""Run the data quality gate on the weak and clean order extracts."""

from __future__ import annotations

import re
import runpy
import subprocess
import sys
from datetime import date
from pathlib import Path

SKILL = Path(__file__).resolve().parents[1] / ".claude/skills/data/data-quality-gates"
FENCE = re.compile(r"(?m)^\x60\x60\x60(\w+)\n([\s\S]*?)^\x60\x60\x60$")


def _fences(edition: str) -> list[tuple[str, str]]:
    return FENCE.findall((SKILL / edition).read_text(encoding="utf-8"))


def _blocks() -> dict[str, str]:
    english = _fences("SKILL.md")
    texts = [source for language, source in english if language == "text"]
    output = texts[2]
    clean_csv = output.split("Clean extract orders-ok.csv:\n", 1)[1].split("\nOutput:", 1)[0]
    return {
        "customers": texts[0],
        "weak": texts[1],
        "gate": next(source for language, source in english if language == "python"),
        "output": output,
        "clean": clean_csv,
    }


def _workspace(tmp_path: Path) -> Path:
    blocks = _blocks()
    (tmp_path / "customers.csv").write_text(blocks["customers"], encoding="utf-8")
    (tmp_path / "orders-weak.csv").write_text(blocks["weak"], encoding="utf-8")
    (tmp_path / "orders-ok.csv").write_text(blocks["clean"], encoding="utf-8")
    (tmp_path / "quality_gate.py").write_text(blocks["gate"], encoding="utf-8")
    return tmp_path


def _run(work: Path, orders: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, "quality_gate.py", orders, "customers.csv", "2026-12-21"], cwd=work, capture_output=True, text=True, timeout=30, check=False
    )


def test_both_editions_share_identical_code_blocks() -> None:
    english = _fences("SKILL.md")
    assert english == _fences("SKILL.ru.md")
    assert [language for language, _ in english] == ["text", "text", "python", "text"]


def test_gate_reports_six_findings_and_passes_the_clean_extract(tmp_path: Path) -> None:
    work = _workspace(tmp_path)
    weak = _run(work, "orders-weak.csv")
    assert weak.returncode == 1 and weak.stderr == ""
    assert weak.stdout.strip().splitlines() == [
        "row 3: order_id: duplicate O-1001",
        "row 4: customer_id: C9 does not exist in customers.csv",
        'row 5: amount: expected a number between 0.01 and 100000, got "ten"',
        "row 6: amount: -5.00 is outside 0.01..100000",
        'row 6: status: "shipped" is not one of paid, pending, refunded',
        "freshness: newest updated_at is 2026-12-02, older than 7 days before 2026-12-21",
    ]
    ok = _run(work, "orders-ok.csv")
    assert ok.returncode == 0 and ok.stdout.strip() == "Data quality gate OK (5 rows)"
    assert "Output: Data quality gate OK (5 rows)" in _blocks()["output"]


def test_gate_stops_on_schema_errors_and_empty_files(tmp_path: Path) -> None:
    work = _workspace(tmp_path)
    check_orders = runpy.run_path(str(work / "quality_gate.py"))["check_orders"]
    customers = work / "customers.csv"
    (work / "no-columns.csv").write_text("order_id,customer_id\nO-1,C1\n", encoding="utf-8")
    assert check_orders(work / "no-columns.csv", customers, date(2026, 12, 21)) == [
        "schema: missing column amount", "schema: missing column status", "schema: missing column updated_at",
    ]
    (work / "empty.csv").write_text("order_id,customer_id,amount,status,updated_at\n", encoding="utf-8")
    assert check_orders(work / "empty.csv", customers, date(2026, 12, 21)) == ["rows: the orders file has no data rows"]
    (work / "bad-date.csv").write_text(
        "order_id,customer_id,amount,status,updated_at\nO-1,C1,10,paid,21.12.2026\n", encoding="utf-8"
    )
    assert check_orders(work / "bad-date.csv", customers, date(2026, 12, 21)) == [
        'row 2: updated_at: expected YYYY-MM-DD, got "21.12.2026"'
    ]
