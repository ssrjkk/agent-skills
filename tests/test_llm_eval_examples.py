"""Run the exact self-contained examples from the LLM eval skill, by ssrjkk."""

from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path

import pytest

SKILL = Path(__file__).resolve().parents[1] / ".claude/skills/ai/llm-evals"


@pytest.mark.parametrize("filename", ["SKILL.md", "SKILL.ru.md"])
def test_reader_can_run_eval_gate_from_the_published_example(filename: str, tmp_path: Path) -> None:
    text = (SKILL / filename).read_text(encoding="utf-8")
    blocks = re.findall(r"^```python\n(.*?)^```[ \t]*$", text, re.MULTILINE | re.DOTALL)
    assert len(blocks) == 4
    file = tmp_path / "eval_demo.py"
    file.write_text("\n\n".join(blocks), encoding="utf-8")

    for mode, code, checks in (
        ("unchanged", 0, ("baseline 3/4, candidate 3/4", "null-fields: malformed -> malformed", "PASS")),
        ("same-score", 1, ("baseline 3/4, candidate 3/4", "required-name: pass -> refusal", "BLOCK: required-name: refusal")),
        ("drop", 1, ("baseline 3/4, candidate 2/4", "no-company: pass -> incomplete", "BLOCK: overall pass count fell below baseline")),
    ):
        run = subprocess.run(
            [sys.executable, "-I", "-S", str(file), mode], cwd=tmp_path,
            capture_output=True, check=False, text=True,
        )
        assert run.returncode == code, run.stderr
        assert all(check in run.stdout for check in checks), run.stdout
