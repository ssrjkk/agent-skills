"""Check exact bilingual career, explanation and engineering examples."""
from __future__ import annotations

import itertools
import os
import re
import runpy
import subprocess
import sys
from bisect import bisect_left
from collections.abc import Callable
from pathlib import Path
from typing import cast

import pytest
import yaml

SKILLS = Path(__file__).resolve().parents[1] / ".claude/skills"
FENCE = re.compile(r"(?m)^\x60\x60\x60(\w+)\n([\s\S]*?)^\x60\x60\x60$")


def _examples(skill: str, language: str) -> list[str]:
    docs = [SKILLS / skill / name for name in ("SKILL.md", "SKILL.ru.md")]
    blocks = [FENCE.findall(path.read_text(encoding="utf-8")) for path in docs]
    assert blocks[0] == blocks[1]
    return [source for lang, source in blocks[0] if lang == language]


def _script(path: Path, name: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, name], cwd=path, capture_output=True, text=True,
        timeout=20, check=False,
    )


def test_code_review_report_contract_example(tmp_path: Path) -> None:
    good, check = _examples("engineering/code-review", "python")
    (tmp_path / "check_report.py").write_text(check, encoding="utf-8")
    report = tmp_path / "report.py"
    flawed = good.replace("sample_count == 0", "total == 0")
    assert flawed != good
    report.write_text(flawed, encoding="utf-8")
    failing = _script(tmp_path, "check_report.py")
    assert failing.returncode != 0 and "Measured zero must remain a number" in failing.stderr
    report.write_text(good, encoding="utf-8")
    result = _script(tmp_path, "check_report.py")
    assert result.returncode == 0 and result.stdout.strip() == "Report contract OK"


def test_explain_anything_lower_bound_example(tmp_path: Path) -> None:
    [source] = _examples("education/explain-anything", "python")
    module = tmp_path / "lower_bound.py"
    module.write_text(source, encoding="utf-8")
    result = _script(tmp_path, "lower_bound.py")
    assert result.returncode == 0 and result.stdout.strip() == "Lower-bound examples OK"
    locate = cast(Callable[[list[int], int], int], runpy.run_path(str(module))["lower_bound"])
    for size in range(6):
        for sequence in itertools.combinations_with_replacement(range(-2, 3), size):
            values = list(sequence)
            for target in range(-3, 4):
                assert locate(values, target) == bisect_left(values, target)


def test_career_architect_metric_example(tmp_path: Path) -> None:
    [source] = _examples("education/ai-coder-career-architect", "python")
    [sample] = _examples("education/ai-coder-career-architect", "csv")
    (tmp_path / "summarize.py").write_text(source, encoding="utf-8")
    timings = tmp_path / "timings.csv"
    timings.write_text(sample, encoding="utf-8")
    result = _script(tmp_path, "summarize.py")
    assert result.returncode == 0
    assert result.stdout.strip() == "n/group=5; 12.0 s -> 9.0 s; reduction=25.0%"
    for altered, message in (
        (sample.replace("10,8", "nan,8"), "finite and positive"),
        (sample.replace("10,8", "0,8"), "finite and positive"),
        ("\n".join(sample.splitlines()[:-1]), "five comparable runs"),
    ):
        timings.write_text(altered, encoding="utf-8")
        failed = _script(tmp_path, "summarize.py")
        assert failed.returncode != 0 and message in failed.stderr


def test_claude_commands_example_shape() -> None:
    [skill] = _examples("engineering/claude-code-commands", "markdown")
    _, metadata, body = skill.split("---", 2)
    assert yaml.safe_load(metadata)["disable-model-invocation"] is True
    assert yaml.safe_load(metadata)["name"] == "docs-check"
    assert "$ARGUMENTS" in body
    [session] = _examples("engineering/claude-code-commands", "text")
    assert session.splitlines() == ["/help", "/docs-check README.md", "/diff"]


def test_claude_commands_installed_help_example(tmp_path: Path) -> None:
    [shell] = _examples("engineering/claude-code-commands", "bash")
    if os.environ.get("RUN_CLAUDE_COMMANDS_SKILL") != "1":
        pytest.skip("Set RUN_CLAUDE_COMMANDS_SKILL=1 to install and check the unauthenticated CLI")
    env = {
        "PATH": os.environ["PATH"],
        "HOME": str(tmp_path),
        "CLAUDE_CONFIG_DIR": str(tmp_path / "claude-config"),
        "DISABLE_TELEMETRY": "1",
        "DISABLE_ERROR_REPORTING": "1",
        "DISABLE_AUTOUPDATER": "1",
        **{k: v for k, v in os.environ.items() if k.lower() in {
            "http_proxy", "https_proxy", "no_proxy", "npm_config_cache", "tmpdir",
            "npm_config_http_proxy", "npm_config_https_proxy", "npm_config_registry",
            "ssl_cert_file", "request_ca_bundle", "requests_ca_bundle", "node_extra_ca_certs",
        }},
        "npm_config_audit": "false",
        "npm_config_fund": "false",
    }
    result = subprocess.run(
        ["bash", "-ec", shell], cwd=tmp_path, env=env, capture_output=True,
        text=True, timeout=180, check=False,
    )
    assert result.returncode == 0, result.stderr
    assert "2.1.346 (Claude Code)" in result.stdout
    assert "Usage: claude" in result.stdout and "--print" in result.stdout

