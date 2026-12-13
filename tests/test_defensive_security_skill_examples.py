"""Run local defensive examples. Set DEFENSIVE_SKILL_JWT_PYTHON for pinned PyJWT."""

import os
import re
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1] / ".claude" / "skills" / "security"


@pytest.mark.parametrize("file", ["SKILL.md", "SKILL.ru.md"])
@pytest.mark.parametrize(
    ("skill", "expected"),
    [
        ("api-security", "API authorization policy OK"),
        ("oauth2-jwt", "JWT verification OK"),
        ("owasp-web-security", "Parameterized data layer OK"),
        ("secrets-management", "Secret configuration contract OK"),
    ],
)
def test_defensive_security_documented_example(
    tmp_path: Path, file: str, skill: str, expected: str
) -> None:
    python = sys.executable
    if skill == "oauth2-jwt":
        versioned_python = os.getenv("DEFENSIVE_SKILL_JWT_PYTHON")
        if not versioned_python:
            pytest.skip("set DEFENSIVE_SKILL_JWT_PYTHON with PyJWT 2.15.1 installed")
        python = versioned_python
    markdown = (ROOT / skill / file).read_text(encoding="utf-8")
    demo = re.search(r"```python\n(.*?)\n```", markdown, re.S)
    assert demo is not None
    script = tmp_path / "demo.py"
    script.write_text(demo[1] + "\n", encoding="utf-8")
    run = subprocess.run(
        [python, str(script)],
        cwd=tmp_path,
        timeout=10,
        check=False,
        capture_output=True,
        text=True,
    )
    assert run.returncode == 0, run.stdout + run.stderr
    assert run.stdout.strip() == expected
    assert run.stderr == ""
