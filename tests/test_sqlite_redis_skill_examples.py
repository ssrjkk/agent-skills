"""Replay the published examples; Redis requires locally installed binaries."""
from __future__ import annotations

import os
import re
import shutil
import sqlite3
import subprocess
import sys
from pathlib import Path

import pytest

SKILLS = Path(__file__).resolve().parents[1] / ".claude/skills/database"


@pytest.mark.parametrize("lang", ["en", "ru"])
@pytest.mark.parametrize("engine", ["sqlite", "redis"])
def test_database_skill_example(engine: str, lang: str, tmp_path: Path) -> None:
    if engine == "sqlite" and sys.version_info < (3, 11):
        pytest.skip("SQLite example uses sqlite_errorcode, added in Python 3.11")
    if engine == "sqlite" and sqlite3.sqlite_version_info < (3, 37):
        pytest.skip("SQLite STRICT tables require SQLite 3.37 or newer")
    env = os.environ.copy()
    if engine == "redis":
        if not (env.get("REDIS_SERVER") and env.get("REDIS_CLI")):
            pytest.skip("Set REDIS_SERVER and REDIS_CLI to Redis 8.x executables")
        for variable, binary in (("REDIS_SERVER", "redis-server"), ("REDIS_CLI", "redis-cli")):
            tool = shutil.which(env.get(variable, binary))
            if tool is None:
                pytest.skip(f"{binary} is not installed")
            env[variable] = tool
    name = "SKILL.md" if lang == "en" else "SKILL.ru.md"
    doc = (SKILLS / engine / name).read_text(encoding="utf-8")
    example, = (m.group(1) for m in re.finditer(r"(?ms)^```python\n(.*?)^```$", doc))
    script = tmp_path / "demo.py"
    script.write_text(example, encoding="utf-8")
    result = subprocess.run(
        [sys.executable, str(script)], cwd=tmp_path, env=env,
        capture_output=True, text=True, timeout=25, check=False,
    )
    assert result.returncode == 0, result.stderr + result.stdout
    assert result.stdout.rstrip().endswith("verified")
