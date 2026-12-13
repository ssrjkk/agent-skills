"""Execute offline bilingual AI workflow docs; registry uses optional MLFLOW_SKILL_PYTHON."""

import os
import re
import subprocess
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[1]
SKILLS = REPO / ".claude/skills/ai"


def _snippets(skill: str, lang: str) -> list[str]:
    filename = "SKILL.md" if lang == "en" else "SKILL.ru.md"
    text = (SKILLS / skill / filename).read_text(encoding="utf-8")
    return [match.group(1) for match in re.finditer(r"^```python\n(.*?)^```$", text, re.M | re.S)]


def _execute(
    directory: Path, source: str, filename: str, python: str = sys.executable,
    extra_env: dict[str, str] | None = None,
) -> None:
    script = directory / filename
    script.write_text(source, encoding="utf-8")
    env = {**os.environ, "PYTHONPATH": str(REPO / "src"), **(extra_env or {})}
    result = subprocess.run(
        [python, str(script)],
        cwd=directory, env=env, capture_output=True, text=True,
        check=False, timeout=90,
    )
    assert result.returncode == 0, result.stdout + result.stderr


@pytest.mark.parametrize("lang", ["en", "ru"])
def test_finetuning_data_preflight(lang: str, tmp_path: Path) -> None:
    preflight, trainer = _snippets("llm-finetuning", lang)
    compile(trainer, "<TRL wiring sketch>", "exec")
    _execute(tmp_path, preflight, "preflight.py")


@pytest.mark.parametrize("lang", ["en", "ru"])
def test_model_promotion_gate(lang: str, tmp_path: Path) -> None:
    gate, _ = _snippets("mlops", lang)
    _execute(tmp_path, gate, "gate.py")


@pytest.mark.parametrize("lang", ["en", "ru"])
def test_mlflow_registry_alias_rollback(lang: str, tmp_path: Path) -> None:
    mlflow_python = os.environ.get("MLFLOW_SKILL_PYTHON")
    if not mlflow_python:
        pytest.skip("set MLFLOW_SKILL_PYTHON to test the MLflow example")
    gate, registry = _snippets("mlops", lang)
    (tmp_path / "gate.py").write_text(gate, encoding="utf-8")
    _execute(tmp_path, registry, "registry_lab.py", python=mlflow_python, extra_env={
        "MLFLOW_DISABLE_TELEMETRY": "true",
        "MLFLOW_DISABLE_AGENT_HINT": "1",
    })


@pytest.mark.parametrize("lang", ["en", "ru"])
def test_margins_documented_sdk_contracts(lang: str, tmp_path: Path) -> None:
    baseline, calibration, history = _snippets("margins", lang)
    for index, snippet in enumerate((baseline, calibration, history), start=1):
        _execute(tmp_path, snippet, f"margins_{index}.py")


@pytest.mark.parametrize("lang", ["en", "ru"])
def test_guardrails_read_only_authorization(lang: str, tmp_path: Path) -> None:
    module, checks = _snippets("llm-guardrails", lang)
    (tmp_path / "guard.py").write_text(module, encoding="utf-8")
    _execute(tmp_path, checks, "check_guard.py")
