"""Run the learner-facing Django and Express snippets in clean directories."""
from __future__ import annotations

import os
import re
import subprocess
from pathlib import Path

import pytest

SOURCE = Path(__file__).resolve().parents[1] / ".claude/skills/backend"


def _extract(skill: str, lang: str, language: str) -> tuple[str, str]:
    filename = "SKILL.md" if lang == "en" else "SKILL.ru.md"
    source = (SOURCE / skill / filename).read_text(encoding="utf-8")
    application, checks = (m.group(1) for m in re.finditer(rf"(?ms)^```{language}\n(.*?)^```$", source))
    return application, checks


def _run(command: list[str], cwd: Path) -> str:
    p = subprocess.run(command, cwd=cwd, timeout=25, capture_output=True, text=True)
    log = p.stdout + "\n" + p.stderr
    assert p.returncode == 0, log
    return log


@pytest.mark.parametrize("lang", ["en", "ru"])
def test_django_documented_contract(lang: str, tmp_path: Path) -> None:
    launcher = os.environ.get("DJANGO_SKILL_PYTHON")
    if not launcher:
        pytest.skip("Set DJANGO_SKILL_PYTHON to a Python environment with Django 5.2.")
    app, checks = _extract("django", lang, "python")
    (tmp_path / "quote_lab.py").write_text(app, encoding="utf-8")
    (tmp_path / "test_quote.py").write_text(checks, encoding="utf-8")
    assert "Ran 3 tests" in _run([launcher, "-m", "unittest", "-v", "test_quote"], tmp_path)


@pytest.mark.parametrize("lang", ["en", "ru"])
def test_express_documented_contract(lang: str, tmp_path: Path) -> None:
    modules = os.environ.get("EXPRESS_SKILL_NODE_MODULES")
    if not modules:
        pytest.skip("Set EXPRESS_SKILL_NODE_MODULES to a directory containing Express 5.")
    app, checks = _extract("express", lang, "javascript")
    (tmp_path / "node_modules").symlink_to(Path(modules).resolve(), target_is_directory=True)
    (tmp_path / "quote.mjs").write_text(app, encoding="utf-8")
    (tmp_path / "quote.test.mjs").write_text(checks, encoding="utf-8")
    assert "# pass 3" in _run(["node", "--test", "--test-reporter=tap", "quote.test.mjs"], tmp_path)
