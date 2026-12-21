"""Run the ADR validator on the draft set and after applying the documented fixes."""

from __future__ import annotations

import re
import runpy
import subprocess
import sys
from pathlib import Path

SKILL = Path(__file__).resolve().parents[1] / ".claude/skills/engineering/adr"
FENCE = re.compile(r"(?m)^\x60\x60\x60(\w+)\n([\s\S]*?)^\x60\x60\x60$")


def _fences(edition: str) -> list[tuple[str, str]]:
    return FENCE.findall((SKILL / edition).read_text(encoding="utf-8"))


def _blocks() -> dict[str, object]:
    english = _fences("SKILL.md")
    records = [source for language, source in english if language == "markdown"]
    return {
        "first": records[0],
        "second": records[1],
        "draft": records[2],
        "validator": next(source for language, source in english if language == "python"),
        "output": next(source for language, source in english if language == "text"),
    }


def _draft_set(tmp_path: Path) -> Path:
    blocks = _blocks()
    folder = tmp_path / "adr"
    folder.mkdir()
    (folder / "0001-record-architecture-decisions.md").write_text(str(blocks["first"]), encoding="utf-8")
    (folder / "0002-use-shared-postgres-cache.md").write_text(str(blocks["second"]), encoding="utf-8")
    (folder / "0004-use-sqlite-for-local-cache.md").write_text(str(blocks["draft"]), encoding="utf-8")
    (tmp_path / "adr_lint.py").write_text(str(blocks["validator"]), encoding="utf-8")
    return folder


def _run(tmp_path: Path) -> subprocess.CompletedProcess[str]:
    return subprocess.run([sys.executable, "adr_lint.py", "adr"], cwd=tmp_path, capture_output=True, text=True, timeout=30, check=False)


def test_both_editions_share_identical_code_blocks() -> None:
    english = _fences("SKILL.md")
    assert english == _fences("SKILL.ru.md")
    assert [language for language, _ in english] == ["markdown", "markdown", "markdown", "python", "text"]


def test_validator_reports_four_problems_then_passes_after_documented_fixes(tmp_path: Path) -> None:
    folder = _draft_set(tmp_path)
    weak = _run(tmp_path)
    assert weak.returncode == 1 and weak.stderr == ""
    assert weak.stdout.strip().splitlines() == [
        '0004: title: heading must start with "0004 "',
        "0004: missing-section ## Alternatives considered",
        "sequence: missing ADR 0003",
        '0004: supersession: supersedes 0002, so 0002 status must be "superseded by 0004"',
    ]

    old = folder / "0004-use-sqlite-for-local-cache.md"
    draft = old.read_text(encoding="utf-8")
    draft = draft.replace("# Use SQLite for the local cache", "# 0003 Use SQLite for the local cache", 1)
    draft += "\n## Alternatives considered\nKeep the shared PostgreSQL cache: one copy, but every report pays a network hop.\n"
    (folder / "0003-use-sqlite-for-local-cache.md").write_text(draft, encoding="utf-8")
    old.unlink()
    second = folder / "0002-use-shared-postgres-cache.md"
    second.write_text(second.read_text(encoding="utf-8").replace("- Status: accepted", "- Status: superseded by 0003", 1), encoding="utf-8")

    fixed = _run(tmp_path)
    assert fixed.returncode == 0 and fixed.stdout.strip() == "ADRs OK"


def test_validator_edge_cases(tmp_path: Path) -> None:
    folder = _draft_set(tmp_path)
    lint = runpy.run_path(str(tmp_path / "adr_lint.py"))["lint"]
    (folder / "README.md").write_text("# ADR folder\n", encoding="utf-8")
    assert _run(tmp_path).returncode == 1  # README is ignored, the four draft problems remain
    (folder / "3-bad-name.md").write_text("# 3 bad\n", encoding="utf-8")
    flagged = lint(folder)
    assert "3-bad-name.md: filename: use NNNN-kebab-case.md" in flagged

    clean = tmp_path / "clean"
    clean.mkdir()
    (clean / "0001-first.md").write_text(
        "# 0001 First\n\n- Status: accepted\n- Date: 2026-12-10\n\n## Context\nc\n\n## Decision\nd\n\n"
        "## Consequences\nq\n\n## Alternatives considered\na\n",
        encoding="utf-8",
    )
    assert lint(clean) == []
    (clean / "0001-first.md").write_text(
        "# 0001 First\n\n- Status: accepted\n- Date: 10.12.2026\n- Supersedes: 0002\n\n## Context\n\n## Decision\nd\n\n"
        "## Consequences\nq\n\n## Alternatives considered\na\n",
        encoding="utf-8",
    )
    broken = "\n".join(lint(clean))
    for expected in ("date: use YYYY-MM-DD", "empty-section ## Context", "supersedes missing ADR 0002"):
        assert expected in broken, expected
    (clean / "0001-first.md").write_text(
        "# 0001 First\n\n- Status: superseded by 0002\n- Date: 2026-12-10\n\n## Context\nc\n\n## Decision\nd\n\n"
        "## Consequences\nq\n\n## Alternatives considered\na\n",
        encoding="utf-8",
    )
    assert any("status says superseded by 0002, but 0002 does not supersede it" in problem for problem in lint(clean))
    (clean / "0001-first.md").write_text(
        "# 0001 First\n\n- Status: maybe\n- Date: 2026-12-10\n\n## Context\nc\n\n## Decision\nd\n\n## Consequences\nq\n\n## Alternatives considered\na\n",
        encoding="utf-8",
    )
    assert any("status: invalid or missing Status (maybe)" in problem for problem in lint(clean))


def test_output_block_names_the_fix_steps() -> None:
    output = str(_blocks()["output"])
    for needle in ("0003-use-sqlite-for-local-cache.md", 'Status to "superseded by 0003"', "ADRs OK"):
        assert needle in output, needle
