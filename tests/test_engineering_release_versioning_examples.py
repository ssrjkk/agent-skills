"""Run the SemVer bump helper on the conventional commit log and on its edge cases."""

from __future__ import annotations

import re
import runpy
import subprocess
import sys
from pathlib import Path
from typing import Any

import pytest

SKILL = Path(__file__).resolve().parents[1] / ".claude/skills/engineering/release-versioning"
FENCE = re.compile(r"(?m)^\x60\x60\x60(\w+)\n([\s\S]*?)^\x60\x60\x60$")


def _fences(edition: str) -> list[tuple[str, str]]:
    return FENCE.findall((SKILL / edition).read_text(encoding="utf-8"))


def _blocks() -> dict[str, str]:
    english = _fences("SKILL.md")
    texts = [source for language, source in english if language == "text"]
    return {
        "commits": texts[0],
        "python": next(source for language, source in english if language == "python"),
        "output": texts[1],
        "table": texts[2],
    }


def test_both_editions_share_identical_code_blocks() -> None:
    english = _fences("SKILL.md")
    assert english == _fences("SKILL.ru.md")
    assert [language for language, _ in english] == ["text", "python", "text", "text"]


def test_cli_prints_the_documented_major_release_and_changelog(tmp_path: Path) -> None:
    blocks = _blocks()
    script = tmp_path / "release_bump.py"
    script.write_text(blocks["python"], encoding="utf-8")
    (tmp_path / "commits.txt").write_text(blocks["commits"], encoding="utf-8")
    run = subprocess.run([sys.executable, "release_bump.py", "1.4.2", "commits.txt"], cwd=tmp_path, capture_output=True, text=True, timeout=30, check=False)
    assert run.returncode == 0 and run.stderr == ""
    assert run.stdout.strip() == blocks["output"].strip()
    assert run.stdout.splitlines()[:2] == ["current: 1.4.2", "next: 2.0.0 (major)"]
    assert "docs" not in run.stdout and "chore" not in run.stdout and "skipped" not in run.stdout

    (tmp_path / "commits.txt").write_text("fix: handle an empty file\nMerge branch 'main'\nnot a commit\n", encoding="utf-8")
    mixed = subprocess.run([sys.executable, "release_bump.py", "1.4.2", "commits.txt"], cwd=tmp_path, capture_output=True, text=True, timeout=30, check=False)
    assert mixed.returncode == 0
    assert mixed.stdout.splitlines() == [
        "current: 1.4.2", "next: 1.4.3 (patch)", "## 1.4.3", "### Fixes", "- handle an empty file", "skipped non-conventional lines: 2",
    ]


def test_bump_and_changelog_rules(tmp_path: Path) -> None:
    script = tmp_path / "release_bump.py"
    script.write_text(_blocks()["python"], encoding="utf-8")
    module = runpy.run_path(str(script))
    parse_commits, bump, changelog = module["parse_commits"], module["bump"], module["changelog"]

    def commits(text: str) -> list[dict[str, Any]]:
        parsed, skipped = parse_commits(text)
        assert skipped == []
        result: list[dict[str, Any]] = parsed
        return result

    assert bump("1.4.2", commits("docs: guide\nchore: deps\nrefactor: tidy\nci: cache\ntest: add\n")) == ("1.4.2", "none")
    assert bump("1.4.2", commits("fix: crash\nperf: cache\n")) == ("1.4.3", "patch")
    assert bump("1.4.2", commits("feat(ui): tabs\nfix: crash\n")) == ("1.5.0", "minor")
    assert bump("1.4.2", commits("feat(ui): tabs\nfix!: drop old flag\n")) == ("2.0.0", "major")
    with pytest.raises(ValueError, match="not a semantic version"):
        bump("v1.4.2", commits("fix: crash"))
    with pytest.raises(ValueError):
        bump("1.4", commits("fix: crash"))

    entries = commits("feat!: drop Python 3.8\nfeat(parser): support aliases\nfix: empty config\nperf(search): cache index\n")
    assert changelog("2.0.0", entries) == [
        "## 2.0.0",
        "### Breaking changes", "- drop Python 3.8",
        "### Features", "- parser: support aliases",
        "### Fixes", "- empty config",
        "### Performance", "- search: cache index",
    ]
    assert changelog("1.4.2", commits("docs: guide\n")) == ["## 1.4.2"]
    table = _blocks()["table"]
    for row in ("2.0.0  major", "1.5.0  minor", "1.4.3  patch", "none (no release)", "0.y.z caveat"):
        assert row in table, row
