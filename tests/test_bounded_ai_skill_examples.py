"""Replay bilingual agent fixtures; set BOUNDED_AI_MCP_PYTHON for the SDK test."""

import os
import re
import subprocess
import sys
from pathlib import Path

import pytest

SKILLS = Path(__file__).resolve().parents[1] / ".claude/skills/ai"
EXAMPLE = re.compile(r"<!-- bounded-ai-smoke -->\n```python\n(.*?)\n```", re.S)


def _load(tmp_path: Path, skill: str, suffix: str) -> Path:
    markdown = (SKILLS / skill / f"SKILL{suffix}.md").read_text(encoding="utf-8")
    matches = EXAMPLE.findall(markdown)
    assert len(matches) == 1
    path = tmp_path / "workshop_fixture.py"
    path.write_text(matches[0], encoding="utf-8")
    return path


def _run(path: Path, python: str = sys.executable) -> str:
    result = subprocess.run(
        [python, str(path)],
        cwd=path.parent,
        capture_output=True,
        text=True,
        check=False,
        timeout=30,
    )
    assert result.returncode == 0, result.stdout + result.stderr
    return result.stdout


@pytest.mark.parametrize("suffix", ["", ".ru"])
def test_bounded_agent_example(tmp_path: Path, suffix: str) -> None:
    script = _load(tmp_path, "agent-development", suffix)
    assert _run(script).splitlines() == ["finished", "The demo opens at 09:00."]
    case = tmp_path / "cases.py"
    case.write_text(
        """from workshop_fixture import Call, run

assert run(lambda _: Call('write_note', 'hours')) == ('invalid-tool-or-key', [])
assert run(lambda _: Call('read_note', 'invalid')) == ('invalid-tool-or-key', [])
assert run(lambda _: Call('read_note', 'hours')) == ('repeated-call', ['The demo opens at 09:00.'])
assert run(lambda _: Call('read_note', 'hours'), 1) == ('budget-exhausted', ['The demo opens at 09:00.'])
try:
    run(lambda _: None, 0)
except ValueError:
    pass
else:
    raise AssertionError('accepted a zero-step budget')
""",
        encoding="utf-8",
    )
    _run(case)


@pytest.mark.parametrize("suffix", ["", ".ru"])
def test_orchestration_example(tmp_path: Path, suffix: str) -> None:
    script = _load(tmp_path, "multi-agent-orchestration", suffix)
    assert _run(script).splitlines() == [
        "one ok 2",
        "two ok 2",
        "bad invalid-input None",
        "other unsupported-kind None",
    ]
    case = tmp_path / "cases.py"
    case.write_text(
        """from workshop_fixture import Job, WORKERS, orchestrate

def must_not_run(text):
    raise AssertionError('started before validating the batch')

WORKERS['words'] = must_not_run
cases = (
    [Job('a', 'words', 'a'), Job('a', 'words', 'b')],
    [Job(str(i), 'words', 'a') for i in range(7)],
    [Job('a', 'words', 'x' * 2001)],
)
for records in cases:
    try:
        orchestrate(records)
    except ValueError:
        continue
    raise AssertionError('accepted an invalid job batch')
""",
        encoding="utf-8",
    )
    _run(case)


@pytest.mark.parametrize("suffix", ["", ".ru"])
def test_mcp_stdio_example(tmp_path: Path, suffix: str) -> None:
    python = os.environ.get("BOUNDED_AI_MCP_PYTHON")
    if not python:
        pytest.skip("set BOUNDED_AI_MCP_PYTHON to a Python executable with mcp 1.30.0")
    assert _run(_load(tmp_path, "mcp-servers", suffix), python).strip() == "tool, schema and resource OK"
