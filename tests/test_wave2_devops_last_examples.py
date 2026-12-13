"""Run the exact bilingual DevOps fixtures without external services."""

from __future__ import annotations

import os
import re
import subprocess
import sys
from pathlib import Path

import pytest

SKILLS = Path(__file__).resolve().parents[1] / ".claude/skills/devops"


@pytest.mark.parametrize(
    ("slug", "output"),
    [
        ("observability-llm", "minimal telemetry contract: PASS"),
        ("observability-sre-highload", "weighted service signal: PASS"),
        ("platform-engineering", "platform catalog contract: PASS"),
        ("prometheus-grafana", "alert threshold and no-data fixture: PASS"),
        ("serverless-ai", "bounded inference ingress: PASS"),
        ("sre-slos", "multiwindow error-budget burn: PASS"),
        ("terraform", "local Terraform input precheck: PASS"),
    ],
)
@pytest.mark.parametrize("filename", ["SKILL.md", "SKILL.ru.md"])
def test_bilingual_ops_contract(
    slug: str, output: str, filename: str, tmp_path: Path
) -> None:
    text = (SKILLS / slug / filename).read_text(encoding="utf-8")
    blocks = re.findall(r"^```python\n(.*?)^```$", text, re.MULTILINE | re.DOTALL)
    assert len(blocks) == 1
    script = tmp_path / "demo.py"
    script.write_text(blocks[0], encoding="utf-8")
    run = subprocess.run(
        [sys.executable, "-I", "-S", str(script)],
        cwd=tmp_path, capture_output=True, check=False, text=True, timeout=10,
    )
    assert run.returncode == 0, run.stderr
    assert run.stdout.strip() == output


@pytest.mark.parametrize("filename", ["SKILL.md", "SKILL.ru.md"])
@pytest.mark.parametrize(
    ("binary", "slug", "lang", "filenames", "commands"),
    [
        ("WAVE2_TERRAFORM_BIN", "terraform", "hcl", ("main.tf", "main.tftest.hcl"), (
            ("fmt", "-check"), ("init", "-backend=false", "-input=false"), ("validate",), ("test",),
        )),
        ("WAVE2_PROMTOOL_BIN", "prometheus-grafana", "yaml", ("alerts.yml", "alerts.test.yml"), (
            ("check", "rules", "alerts.yml"), ("test", "rules", "alerts.test.yml"),
        )),
    ],
)
def test_native_local_fixtures(
    filename: str,
    binary: str,
    slug: str,
    lang: str,
    filenames: tuple[str, ...],
    commands: tuple[tuple[str, ...], ...],
    tmp_path: Path,
) -> None:
    runtime = os.environ.get(binary)
    if not runtime:
        pytest.skip(f"set {binary} to the absolute path of a trusted local binary")
    assert Path(runtime).is_absolute()
    text = (SKILLS / slug / filename).read_text(encoding="utf-8")
    blocks = re.findall(rf"^```{lang}\n(.*?)^```$", text, re.MULTILINE | re.DOTALL)
    for name, content in zip(filenames, blocks, strict=True):
        (tmp_path / name).write_text(content, encoding="utf-8")
    for command in commands:
        run = subprocess.run(
            [runtime, *command], cwd=tmp_path, capture_output=True, check=False, text=True,
            env={"HOME": str(tmp_path), "TF_IN_AUTOMATION": "1", "CHECKPOINT_DISABLE": "1"},
            timeout=30,
        )
        assert run.returncode == 0, run.stdout + run.stderr
