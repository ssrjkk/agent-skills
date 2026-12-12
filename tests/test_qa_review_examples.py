"""Execute the exact Python published in the two editions of the QA lessons."""

from __future__ import annotations

import os
import re
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]


def examples(skill: str, language: str) -> list[str]:
    filename = "SKILL.md" if language == "en" else "SKILL.ru.md"
    text = (ROOT / ".claude/skills" / skill / filename).read_text(encoding="utf-8")
    return re.findall(r"^\x60\x60\x60python\n(.*?)^\x60\x60\x60$", text, re.M | re.S)


def run(cwd: Path, *args: str) -> subprocess.CompletedProcess[str]:
    env = {k: v for k, v in os.environ.items() if k not in {"PYTHONPATH", "PYTEST_ADDOPTS"}}
    env["PYTEST_DISABLE_PLUGIN_AUTOLOAD"] = "1"
    return subprocess.run(
        [sys.executable, *args], cwd=cwd, env=env, capture_output=True, text=True, check=False, timeout=40
    )


@pytest.mark.parametrize("language", ["en", "ru"])
def test_tdd_red_green_refactor(language: str, tmp_path: Path):
    checks, code = examples("engineering/test-driven-development", language)
    (tmp_path / "test_shipping.py").write_text(checks, encoding="utf-8")
    source = tmp_path / "shipping.py"
    source.write_text(code.replace(">= 2500", "> 2500"), encoding="utf-8")
    red = run(tmp_path, "-B", "-m", "pytest", "-q", "test_shipping.py")
    assert red.returncode == 1, red.stdout + red.stderr
    assert "test_shipping_cost[at-threshold]" in red.stdout
    assert "1 failed, 3 passed" in red.stdout
    source.write_text(code, encoding="utf-8")
    green = run(tmp_path, "-B", "-m", "pytest", "-q", "test_shipping.py")
    assert green.returncode == 0 and "4 passed" in green.stdout, green.stdout + green.stderr
    source.write_text(
        "THRESHOLD_CENTS = 2500\nSHIPPING_CENTS = 500\n\n\n"
        + code.replace(">= 2500 else 500", ">= THRESHOLD_CENTS else SHIPPING_CENTS"),
        encoding="utf-8",
    )
    refactor = run(tmp_path, "-B", "-m", "pytest", "-q", "test_shipping.py")
    assert refactor.returncode == 0 and "4 passed" in refactor.stdout, refactor.stdout + refactor.stderr


@pytest.mark.parametrize("language", ["en", "ru"])
def test_reviewed_ai_cases_have_independent_failure_controls(language: str, tmp_path: Path):
    (code,) = examples("engineering/ai-testing", language)
    source = tmp_path / "test_quantity.py"
    source.write_text(code, encoding="utf-8")
    result = run(tmp_path, "-B", "-m", "pytest", "-q", source.name)
    assert result.returncode == 0 and "9 passed" in result.stdout, result.stdout + result.stderr
    source.write_text(code.replace("min(10, max(1, quantity))", "quantity"), encoding="utf-8")
    disabled = run(tmp_path, "-B", "-m", "pytest", "-q", source.name)
    assert disabled.returncode == 1 and "2 failed, 7 passed" in disabled.stdout, disabled.stdout + disabled.stderr


@pytest.mark.parametrize("language", ["en", "ru"])
def test_browser_contract_matches_visible_states(language: str, tmp_path: Path):
    (code,) = examples("qa/browser-automation", language)
    compile(code, "browser_contract.py", "exec")
    if not os.environ.get("RUN_QA_BROWSER") and not os.environ.get("PLAYWRIGHT_CHROMIUM_EXECUTABLE"):
        pytest.skip("Set RUN_QA_BROWSER=1 with Playwright and Chromium installed to execute the lesson.")
    source = tmp_path / "browser_contract.py"
    source.write_text(code, encoding="utf-8")
    result = run(tmp_path, source.name)
    assert result.returncode == 0 and "3 cases passed" in result.stdout, result.stdout + result.stderr
    source.write_text(code.replace('"Search unavailable";', '"No matches";'), encoding="utf-8")
    mutant = run(tmp_path, source.name)
    assert mutant.returncode != 0 and "Search unavailable" in mutant.stderr and "No matches" in mutant.stderr
