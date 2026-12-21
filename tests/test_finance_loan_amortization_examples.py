"""Run the amortization demo and verify payment, schedule invariants and extra-payment edge cases."""

from __future__ import annotations

import re
import runpy
import subprocess
import sys
from decimal import Decimal
from pathlib import Path
from typing import Any

import pytest

SKILL = Path(__file__).resolve().parents[1] / ".claude/skills/finance/loan-amortization"
FENCE = re.compile(r"(?m)^\x60\x60\x60(\w+)\n([\s\S]*?)^\x60\x60\x60$")
ZERO = Decimal("0.00")


def _fences(edition: str) -> list[tuple[str, str]]:
    return FENCE.findall((SKILL / edition).read_text(encoding="utf-8"))


def _blocks() -> dict[str, str]:
    english = _fences("SKILL.md")
    texts = [source for language, source in english if language == "text"]
    return {
        "rules": texts[0],
        "python": next(source for language, source in english if language == "python"),
        "output": texts[1],
        "invariants": texts[2],
    }


def _load(tmp_path: Path) -> dict[str, Any]:
    script = tmp_path / "amortization.py"
    script.write_text(_blocks()["python"], encoding="utf-8")
    return runpy.run_path(str(script))


def test_both_editions_share_identical_code_blocks() -> None:
    english = _fences("SKILL.md")
    assert english == _fences("SKILL.ru.md")
    assert [language for language, _ in english] == ["text", "python", "text", "text"]


def test_cli_prints_the_documented_schedule(tmp_path: Path) -> None:
    blocks = _blocks()
    script = tmp_path / "amortization.py"
    script.write_text(blocks["python"], encoding="utf-8")
    run = subprocess.run([sys.executable, str(script)], cwd=tmp_path, capture_output=True, text=True, timeout=30, check=False)
    assert run.returncode == 0 and run.stderr == ""
    assert run.stdout.strip() == blocks["output"].strip()
    lines = run.stdout.strip().splitlines()
    assert len(lines) == 7
    assert lines[0] == "loan: 250000.00 at 6.5% for 360 months, payment 1580.17"
    assert lines[1] == "month 1: interest 1354.17, principal 226.00, balance 249774.00"
    assert lines[4] == "month 360: interest 8.52, principal 1572.03, balance 0.00"
    assert lines[5] == "total interest: 318861.58, total paid: 568861.58, months: 360"
    assert lines[6] == "extra 200.00: months 265, interest 221243.14, saved 97618.44, months saved 95"
    for needle in ("rounded half up to cents", "principal = remaining balance", "extra 200.00"):
        assert needle in blocks["rules"], needle


def test_payment_function_rounding_and_invariants(tmp_path: Path) -> None:
    module = _load(tmp_path)
    money, monthly_payment, schedule = module["money"], module["monthly_payment"], module["schedule"]

    assert money(Decimal("2.345")) == Decimal("2.35")
    assert money(Decimal("2.344")) == Decimal("2.34")
    assert monthly_payment(Decimal("250000.00"), Decimal("6.5"), 360) == Decimal("1580.17")
    assert monthly_payment(Decimal("1200.00"), Decimal("0"), 12) == Decimal("100.00")
    assert monthly_payment(Decimal("1000.00"), Decimal("12"), 1) == Decimal("1010.00")

    principal, rate = Decimal("250000.00"), Decimal("6.5")
    rows = schedule(principal, rate, 360)
    assert len(rows) == 360 and rows[0] == (1, Decimal("1354.17"), Decimal("226.00"), Decimal("249774.00"))
    assert rows[-1][0] == 360 and rows[-1][2] == Decimal("1572.03") and rows[-1][3] == ZERO
    assert sum((row[2] for row in rows), ZERO) == principal
    assert sum((row[1] for row in rows), ZERO) == Decimal("318861.58")
    assert sum((row[1] + row[2] for row in rows), ZERO) == Decimal("568861.58")

    monthly_rate = rate / Decimal(100) / Decimal(12)
    previous_balance = principal
    payment = monthly_payment(principal, rate, 360)
    for month, interest, paid, balance in rows:
        assert interest == money(previous_balance * monthly_rate)
        assert previous_balance - paid == balance
        if month < 360:
            assert interest + paid == payment
        previous_balance = balance

    faster = schedule(principal, rate, 360, Decimal("200.00"))
    faster_interest = sum((row[1] for row in faster), ZERO)
    assert len(faster) == 265 and faster[-1][3] == ZERO
    assert sum((row[2] for row in faster), ZERO) == principal
    assert sum((row[1] for row in rows), ZERO) - faster_interest == Decimal("97618.44")
    assert 360 - len(faster) == 95


def test_zero_rate_small_loans_and_invalid_inputs(tmp_path: Path) -> None:
    module = _load(tmp_path)
    monthly_payment, schedule = module["monthly_payment"], module["schedule"]

    zero = schedule(Decimal("1200.00"), Decimal("0"), 12)
    assert len(zero) == 12 and all(row[1] == ZERO and row[2] == Decimal("100.00") for row in zero)
    assert zero[-1] == (12, ZERO, Decimal("100.00"), ZERO)

    one = schedule(Decimal("1000.00"), Decimal("12"), 1)
    assert one == [(1, Decimal("10.00"), Decimal("1000.00"), ZERO)]

    odd = schedule(Decimal("1.00"), Decimal("0"), 3)
    assert [row[2] for row in odd] == [Decimal("0.33"), Decimal("0.33"), Decimal("0.34")]
    assert odd[-1][3] == ZERO

    tiny = schedule(Decimal("100.00"), Decimal("5"), 12)
    assert len(tiny) == 12 and sum((row[2] for row in tiny), ZERO) == Decimal("100.00") and tiny[-1][3] == ZERO

    payoff = schedule(Decimal("100.00"), Decimal("5"), 12, Decimal("500.00"))
    assert payoff == [(1, Decimal("0.42"), Decimal("100.00"), ZERO)]

    with pytest.raises(ValueError):
        monthly_payment(Decimal("0.00"), Decimal("5"), 12)
    with pytest.raises(ValueError):
        monthly_payment(Decimal("1000.00"), Decimal("5"), 0)
    with pytest.raises(ValueError):
        monthly_payment(Decimal("1000.00"), Decimal("-1"), 12)
    with pytest.raises(ValueError):
        schedule(Decimal("1000.00"), Decimal("5"), 12, Decimal("-1.00"))

    table = _blocks()["invariants"]
    for needle in (
        "sum of principal column = principal",
        "last balance",
        "total paid = principal + interest",
        "extra 200.00: months / interest saved",
        "0 % loan: payment = principal / months",
    ):
        assert needle in table, needle
