"""Test the exact SQLite and pandas examples from both lesson editions."""

from __future__ import annotations

import os
import re
import sqlite3
import subprocess
import sys
from contextlib import closing
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
EXPECTED = ["1 | Ada | 2000 | 500 | 1500", "2 | Lin | 500 | 0 | 500", "3 | Sam | 0 | 0 | 0"]


def snippets(slug: str, lang: str, syntax: str) -> list[str]:
    name = "SKILL.md" if lang == "en" else "SKILL.ru.md"
    source = (ROOT / ".claude/skills/data" / slug / name).read_text(encoding="utf-8")
    return re.findall(rf"^\x60\x60\x60{syntax}\n(.*?)^\x60\x60\x60$", source, re.M | re.S)


@pytest.mark.parametrize("lang", ["en", "ru"])
def test_sql_report_preserves_grain_and_totals(lang: str, tmp_path: Path) -> None:
    fixture, query = snippets("sql-querying", lang, "sql")
    (runner,) = snippets("sql-querying", lang, "python")
    for name, source in (("fixture.sql", fixture), ("report.sql", query), ("run_sql.py", runner)):
        (tmp_path / name).write_text(source, encoding="utf-8")
    result = subprocess.run(
        [sys.executable, "-I", "-B", "run_sql.py"],
        cwd=tmp_path, capture_output=True, text=True, check=False, timeout=20,
    )
    assert result.returncode == 0, result.stderr
    assert result.stdout.splitlines() == EXPECTED
    with closing(sqlite3.connect(":memory:")) as conn:
        conn.executescript(fixture)
        rows = conn.execute(query).fetchall()
        total_orders = conn.execute("SELECT SUM(amount_cents) FROM orders").fetchone()[0]
        total_refunds = conn.execute("SELECT SUM(amount_cents) FROM refunds").fetchone()[0]
        assert sum(row[4] for row in rows) == total_orders - total_refunds == 2000
        merely_joined = conn.execute("""
            SELECT SUM(o.amount_cents) - SUM(r.amount_cents)
            FROM customers c
            LEFT JOIN orders o USING (customer_id)
            LEFT JOIN refunds r USING (customer_id)
            WHERE c.customer_id = 1
        """).fetchone()[0]
        assert merely_joined == 3000 != rows[0][4]
        filtered = query.replace("ORDER BY", "WHERE o.gross_cents >= 0\nORDER BY")
        assert [row[0] for row in conn.execute(filtered)] == [1, 2]


@pytest.mark.parametrize("lang", ["en", "ru"])
def test_pandas_matches_sql_and_rejects_bad_keys(lang: str, tmp_path: Path) -> None:
    if os.environ.get("RUN_DATA_EXAMPLES") != "1":
        pytest.skip("Install pandas and set RUN_DATA_EXAMPLES=1 to run the dataframe practice.")
    (code,) = snippets("pandas", lang, "python")
    fixture, query = snippets("sql-querying", lang, "sql")
    (tmp_path / "customer_report.py").write_text(code, encoding="utf-8")
    (tmp_path / "fixture.sql").write_text(fixture, encoding="utf-8")
    (tmp_path / "report.sql").write_text(query, encoding="utf-8")
    env = {k: v for k, v in os.environ.items() if k != "PYTHONPATH"}
    if dependency := os.environ.get("DATA_EXAMPLE_DEPS"):
        env["PYTHONPATH"] = dependency
    smoke = subprocess.run(
        [sys.executable, "-B", "customer_report.py"],
        cwd=tmp_path, env=env, capture_output=True, text=True, check=False, timeout=25,
    )
    assert smoke.returncode == 0 and "1500" in smoke.stdout, smoke.stdout + smoke.stderr
    result = subprocess.run([sys.executable, "-B", "-c", """
import sqlite3
from pathlib import Path
import pandas as pd
from customer_report import customer_report, fixture
root = Path(".")
with sqlite3.connect(":memory:") as conn:
    conn.executescript((root / "fixture.sql").read_text())
    expected = conn.execute((root / "report.sql").read_text()).fetchall()
customers, orders, refunds = fixture()
rows = customer_report(customers, orders, refunds)
assert list(rows.itertuples(index=False, name=None)) == expected
assert str(rows["net_cents"].dtype) == "Int64"

def check_error(inputs, needle):
    try:
        customer_report(*inputs)
    except ValueError as error:
        assert needle in str(error), error
    else:
        raise AssertionError("bad data accepted")

duplicate = pd.concat([customers, customers.iloc[[0]]], ignore_index=True)
check_error((duplicate, orders, refunds), "not unique")
check_error((customers, orders.assign(customer_id=[1, None, 2]), refunds), "known customer")
check_error((customers, orders.assign(customer_id=[1, 99, 2]), refunds), "known customer")
check_error((customers, orders.assign(amount_cents=[100, -1, 30]), refunds), "integer cents")
"""], cwd=tmp_path, env=env, capture_output=True, text=True, check=False, timeout=25)
    assert result.returncode == 0, result.stdout + result.stderr
