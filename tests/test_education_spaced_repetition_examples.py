"""Run the SM-2 scheduler simulation and check its interval, ease and lapse rules."""

from __future__ import annotations

import re
import runpy
import subprocess
import sys
from datetime import date, timedelta
from pathlib import Path

import pytest

SKILL = Path(__file__).resolve().parents[1] / ".claude/skills/education/spaced-repetition"
FENCE = re.compile(r"(?m)^\x60\x60\x60(\w+)\n([\s\S]*?)^\x60\x60\x60$")


def _fences(edition: str) -> list[tuple[str, str]]:
    return FENCE.findall((SKILL / edition).read_text(encoding="utf-8"))


def _blocks() -> dict[str, str]:
    english = _fences("SKILL.md")
    texts = [source for language, source in english if language == "text"]
    return {
        "python": next(source for language, source in english if language == "python"),
        "grades": texts[0],
        "output": texts[1],
        "rules": texts[2],
    }


def test_both_editions_share_identical_code_blocks() -> None:
    english = _fences("SKILL.md")
    assert english == _fences("SKILL.ru.md")
    assert [language for language, _ in english] == ["python", "text", "text", "text"]


def test_simulation_prints_the_documented_schedule(tmp_path: Path) -> None:
    script = tmp_path / "scheduler.py"
    script.write_text(_blocks()["python"], encoding="utf-8")
    run = subprocess.run([sys.executable, str(script)], cwd=tmp_path, capture_output=True, text=True, timeout=30, check=False)
    assert run.returncode == 0 and run.stderr == ""
    assert run.stdout.strip() == _blocks()["output"].strip()
    lines = run.stdout.strip().splitlines()
    assert lines[0] == "start: 2026-01-01 ease 2.50"
    assert lines[1] == "q=4 -> reps 1, interval 1, ease 2.50, due 2026-01-02"
    assert lines[4] == "q=5 -> reps 4, interval 43, ease 2.70, due 2026-03-08"
    assert lines[5] == "q=2 -> reps 0, interval 1, ease 2.70, due 2026-03-09"
    assert lines[7] == "q=5 -> reps 2, interval 6, ease 2.80, due 2026-03-16"


def test_review_rules_ease_floor_and_lapses(tmp_path: Path) -> None:
    script = tmp_path / "scheduler.py"
    script.write_text(_blocks()["python"], encoding="utf-8")
    module = runpy.run_path(str(script))
    card_type, review = module["Card"], module["review"]
    today = date(2026, 5, 1)

    first = card_type(due=today)
    graded = review(first, 5, today)
    assert (graded.ease, graded.interval, graded.reps, graded.due) == (2.6, 1, 1, today + timedelta(days=1))
    assert first.ease == 2.5 and first.reps == 0  # cards are immutable
    assert review(first, 4, today).ease == 2.5
    assert review(first, 3, today).ease == 2.36
    assert review(first, 0, today) == card_type(ease=2.5, interval=1, reps=0, due=today + timedelta(days=1))
    assert review(card_type(ease=2.7, interval=30, reps=5, due=today), 2, today) == card_type(ease=2.7, interval=1, reps=0, due=today + timedelta(days=1))

    with pytest.raises(ValueError, match="between 0 and 5"):
        review(first, 6, today)
    with pytest.raises(ValueError):
        review(first, -1, today)

    card = card_type(due=today)
    for _ in range(40):
        card = review(card, 3, card.due)
    assert card.ease == 1.3 and card.interval >= 1
    growing = review(review(card_type(reps=2, interval=6, ease=2.5, due=today), 4, today), 4, today + timedelta(days=6))
    assert growing.reps == 4 and growing.interval == round(round(6 * 2.5) * 2.5)

    grades, rules = _blocks()["grades"], _blocks()["rules"]
    for needle in ("grade", "ease +0.10", "ease unchanged", "ease -0.14", "lapse", "never drops below 1.3"):
        assert needle in grades, needle
    for needle in ("due <= today", "most overdue first", "Leech", "FSRS", "365 days"):
        assert needle in rules, needle
