"""Exercise the examples copied from the first pytest skill, by ssrjkk."""

from __future__ import annotations

import os
import re
import subprocess
import sys
from pathlib import Path

import pytest

SKILL = Path(__file__).resolve().parents[1] / ".claude/skills/qa/pytest"


@pytest.mark.parametrize("filename", ["SKILL.md", "SKILL.ru.md"])
def test_reader_can_run_examples_and_detect_the_boundary_bug(filename: str, tmp_path: Path) -> None:
    markdown = (SKILL / filename).read_text(encoding="utf-8")
    blocks = re.findall(r"^\x60\x60\x60python\n(.*?)^\x60\x60\x60[ \t]*$", markdown, flags=re.MULTILINE | re.DOTALL)
    assert len(blocks) == 4
    program = "\n\n".join(blocks)
    path = tmp_path / "test_checkout.py"
    path.write_text(program, encoding="utf-8")
    env = {k: v for k, v in os.environ.items() if not k.upper().startswith("PYTEST")}
    env["PYTEST_DISABLE_PLUGIN_AUTOLOAD"] = "1"

    def run() -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [sys.executable, "-m", "pytest", "-q", path.name],
            cwd=tmp_path,
            env=env,
            capture_output=True,
            text=True,
            timeout=30,
            check=False,
        )

    fixed = run()
    assert fixed.returncode == 0, fixed.stdout + fixed.stderr
    assert "7 passed" in fixed.stdout

    assert program.count(">= 3000") == 1
    path.write_text(program.replace(">= 3000", "> 3000"), encoding="utf-8")
    # This second invocation must not reuse assertion-rewritten bytecode.
    for cached in (tmp_path / "__pycache__").glob("test_checkout.*.pyc"):
        cached.unlink()
    mutated = run()
    assert mutated.returncode == 1, mutated.stdout + mutated.stderr
    assert "1 failed, 6 passed" in mutated.stdout
    assert "FAILED test_checkout.py::test_shipping_fee[at-threshold]" in mutated.stdout
