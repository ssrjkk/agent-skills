"""Run the SRT linter on the draft and fixed caption files and on its edge cases."""

from __future__ import annotations

import re
import runpy
import subprocess
import sys
from pathlib import Path

SKILL = Path(__file__).resolve().parents[1] / ".claude/skills/media/caption-qc"
FENCE = re.compile(r"(?m)^\x60\x60\x60(\w+)\n([\s\S]*?)^\x60\x60\x60$")


def _fences(edition: str) -> list[tuple[str, str]]:
    return FENCE.findall((SKILL / edition).read_text(encoding="utf-8"))


def _blocks() -> dict[str, str]:
    english = _fences("SKILL.md")
    srts = [source for language, source in english if language == "srt"]
    texts = [source for language, source in english if language == "text"]
    return {
        "draft": srts[0],
        "python": next(source for language, source in english if language == "python"),
        "output": texts[0],
        "fixed": srts[1],
        "rules": texts[1],
    }


def test_both_editions_share_identical_code_blocks() -> None:
    english = _fences("SKILL.md")
    assert english == _fences("SKILL.ru.md")
    assert [language for language, _ in english] == ["srt", "python", "text", "srt", "text"]


def test_cli_flags_the_draft_and_passes_the_fixed_file(tmp_path: Path) -> None:
    blocks = _blocks()
    (tmp_path / "captions-lint.py").write_text(blocks["python"], encoding="utf-8")
    (tmp_path / "captions-slow.srt").write_text(blocks["draft"], encoding="utf-8")
    (tmp_path / "captions-fixed.srt").write_text(blocks["fixed"], encoding="utf-8")

    def run(name: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [sys.executable, "captions-lint.py", name], cwd=tmp_path, capture_output=True, text=True, timeout=30, check=False
        )

    weak = run("captions-slow.srt")
    assert weak.returncode == 1 and weak.stderr == ""
    assert weak.stdout.strip() == blocks["output"].strip()
    assert weak.stdout.strip().splitlines() == [
        "cue 1: line-length: line 1 has 86 characters, at most 42",
        "cue 1: reading-speed: 57.3 cps > 20",
        "cue 2: overlap: starts at 00:00:02,000 before the previous cue ends at 00:00:02,500",
        "cue 3: duration: 500 ms is shorter than 1000 ms",
        "cue 6: numbering: expected 4, got 6",
        "cue 6: max-lines: 3 lines, at most 2",
        "cue 5: numbering: expected 7, got 5",
    ]
    fixed = run("captions-fixed.srt")
    assert fixed.returncode == 0 and fixed.stderr == ""
    assert fixed.stdout.strip() == "Captions OK (5 cues)"

    (tmp_path / "one.srt").write_text("1\n00:00:01,000 --> 00:00:03,000\nOne clean cue\n", encoding="utf-8")
    single = run("one.srt")
    assert single.returncode == 0 and single.stdout.strip() == "Captions OK (1 cue)"


def test_lint_edge_cases_and_limits(tmp_path: Path) -> None:
    script = tmp_path / "captions-lint.py"
    script.write_text(_blocks()["python"], encoding="utf-8")
    module = runpy.run_path(str(script))
    lint, ms, stamp = module["lint"], module["ms"], module["stamp"]

    assert lint("") == ["file: empty: no cues found"]
    assert lint("  \n\n") == ["file: empty: no cues found"]
    assert stamp(ms("00", "00", "01", "500")) == "00:00:01,500"
    assert stamp(ms("01", "02", "03", "004")) == "01:02:03,004"

    bom = "\ufeff1\n00:00:01,000 --> 00:00:03,000\nThe BOM is ignored.\n"
    assert lint(bom) == []
    crlf = "1\r\n00:00:01,000 --> 00:00:03,000\r\nWindows line endings work.\r\n"
    assert lint(crlf) == []

    bad_minutes = lint("1\n00:00:99,000 --> 00:01:05,000\nToo many seconds.\n")
    assert bad_minutes == ["cue 1: timing: minutes and seconds must be 00-59, got '00:00:99,000 --> 00:01:05,000'"]
    malformed = lint("one\n00:00:01,000 --> 00:00:03,000\nNo cue number.\n")
    assert malformed == ["block 1: malformed: expected a cue number, got 'one'"]
    bad_pattern = lint("1\n00:00:01.000 --> 00:00:03.000\nDots instead of commas.\n")
    assert bad_pattern == ["cue 1: timing: expected HH:MM:SS,mmm --> HH:MM:SS,mmm, got '00:00:01.000 --> 00:00:03.000'"]
    truncated = lint("1\n00:00:01,000 --> 00:00:03,000\n")
    assert truncated == ["cue 1: empty: cue has no text"]
    backwards = lint("1\n00:00:05,000 --> 00:00:04,000\nEnds before it starts.\n")
    assert backwards == ["cue 1: timing: end 00:00:04,000 is not after start 00:00:05,000"]
    too_long = lint("1\n00:00:01,000 --> 00:00:09,500\nA long static cue that should be split.\n")
    assert too_long == ["cue 1: duration: 8500 ms is longer than 7000 ms"]

    exact = "1\n00:00:01,000 --> 00:00:05,200\n" + "a" * 42 + "\n" + "b" * 42 + "\n"
    assert lint(exact) == []  # 84 characters / 4.2 s = 20.0 cps is allowed
    over = "1\n00:00:01,000 --> 00:00:04,200\n" + "a" * 42 + "\n" + "b" * 42 + "\n"
    assert lint(over) == ["cue 1: reading-speed: 26.2 cps > 20"]  # 84 characters / 3.2 s
    long_line = lint("1\n00:00:01,000 --> 00:00:05,000\n" + "x" * 43 + "\n")
    assert long_line == ["cue 1: line-length: line 1 has 43 characters, at most 42"]

    rules = _blocks()["rules"]
    for needle in ("numbering", "line-length", "reading-speed", "overlap", "max-lines", "1,000 - 7,000 ms"):
        assert needle in rules, needle
