"""Run the token-bucket and sliding-window rate limiters and check their edge cases."""

from __future__ import annotations

import re
import runpy
import subprocess
import sys
from pathlib import Path

SKILL = Path(__file__).resolve().parents[1] / ".claude/skills/backend/rate-limiting"
FENCE = re.compile(r"(?m)^\x60\x60\x60(\w+)\n([\s\S]*?)^\x60\x60\x60$")


def _fences(edition: str) -> list[tuple[str, str]]:
    return FENCE.findall((SKILL / edition).read_text(encoding="utf-8"))


def _blocks() -> dict[str, str]:
    english = _fences("SKILL.md")
    texts = [source for language, source in english if language == "text"]
    return {
        "python": next(source for language, source in english if language == "python"),
        "output": texts[0],
        "algorithms": texts[1],
        "edges": texts[2],
    }


def test_both_editions_share_identical_code_blocks() -> None:
    english = _fences("SKILL.md")
    assert english == _fences("SKILL.ru.md")
    assert [language for language, _ in english] == ["python", "text", "text", "text"]


def test_demo_prints_the_documented_trace(tmp_path: Path) -> None:
    script = tmp_path / "rate_limit.py"
    script.write_text(_blocks()["python"], encoding="utf-8")
    run = subprocess.run([sys.executable, str(script)], cwd=tmp_path, capture_output=True, text=True, timeout=30, check=False)
    assert run.returncode == 0 and run.stderr == ""
    assert run.stdout.strip() == _blocks()["output"].strip()
    lines = run.stdout.strip().splitlines()
    assert lines[0] == lines[1] == lines[2] == "a t=0.0 allowed=True retry_after=0.0"
    assert lines[3] == "a t=0.0 allowed=False retry_after=1.0"
    assert lines[4] == "a t=0.5 allowed=False retry_after=0.5"
    assert lines[5] == "a t=1.0 allowed=True retry_after=0.0"
    assert lines[6] == "b t=1.0 allowed=True retry_after=0.0"
    assert lines[7] == "window: [True, True, False, True, True, True]"


def test_bucket_and_window_edge_cases(tmp_path: Path) -> None:
    script = tmp_path / "rate_limit.py"
    script.write_text(_blocks()["python"], encoding="utf-8")
    module = runpy.run_path(str(script))
    bucket_type, window_type = module["TokenBucket"], module["SlidingWindow"]

    bucket = bucket_type(capacity=3, refill_rate=2.0)
    assert [bucket.allow("a", 0.0)[0] for _ in range(4)] == [True, True, True, False]
    assert bucket.allow("a", 0.0)[1] == 0.5
    assert bucket.allow("b", 0.0)[0] is True
    # a full bucket never refills beyond capacity: still only three burst requests after a long idle
    assert [bucket.allow("c", 100.0)[0] for _ in range(4)] == [True, True, True, False]
    # a timestamp that moves backwards never adds tokens and does not let the same seconds mint twice
    bucket.allow("d", 10.0)
    bucket.allow("d", 10.0)
    bucket.allow("d", 10.0)
    assert bucket.allow("d", 5.0) == (False, 0.5)
    assert bucket.allow("d", 10.0) == (False, 0.5)
    assert bucket.allow("d", 10.5) == (True, 0.0)
    # cost above one token needs the full amount
    heavy = bucket_type(capacity=4, refill_rate=1.0)
    assert heavy.allow("k", 0.0, cost=3) == (True, 0.0)
    assert heavy.allow("k", 0.0, cost=2) == (False, 1.0)
    assert heavy.allow("k", 1.0, cost=2) == (True, 0.0)

    window = window_type(limit=2, seconds=10.0)
    assert window.allow("k", 0.0) is True and window.allow("k", 5.0) is True
    assert window.allow("k", 9.99) is False
    assert window.allow("k", 10.0) is True
    assert window.allow("other", 10.0) is True
    tables = _blocks()["algorithms"] + _blocks()["edges"]
    for needle in ("token bucket", "sliding log", "fixed window", "Retry-After", "429", "atomic", "fail-open"):
        assert needle.lower() in tables.lower(), needle
