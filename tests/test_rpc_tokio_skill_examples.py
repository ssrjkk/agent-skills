"""Replay the exact authored gRPC and Tokio examples in disposable projects."""
from __future__ import annotations

import os
import re
import subprocess
from pathlib import Path

import pytest

SKILLS = Path(__file__).resolve().parents[1] / ".claude/skills/backend"


def _source(skill: str, language: str, fence: str) -> str:
    doc = SKILLS / skill / ("SKILL.md" if language == "en" else "SKILL.ru.md")
    source, = (
        match.group(1)
        for match in re.finditer(rf"(?ms)^```{fence}\n(.*?)^```$", doc.read_text(encoding="utf-8"))
    )
    return source


def _run(cmd: list[str], cwd: Path, timeout: int = 30) -> str:
    result = subprocess.run(cmd, cwd=cwd, timeout=timeout, capture_output=True, text=True)
    output = result.stdout + "\n" + result.stderr
    assert result.returncode == 0, output
    return output


@pytest.mark.parametrize("language", ["en", "ru"])
def test_grpc_example(language: str, tmp_path: Path) -> None:
    exe = os.environ.get("GRPC_SKILL_PYTHON")
    if not exe:
        pytest.skip("Set GRPC_SKILL_PYTHON to a Python with grpcio and grpcio-tools 1.86.0.")
    (tmp_path / "greeting.proto").write_text(_source("grpc", language, "proto"), encoding="utf-8")
    (tmp_path / "demo.py").write_text(_source("grpc", language, "python"), encoding="utf-8")
    _run(
        [exe, "-m", "grpc_tools.protoc", "-I.", "--python_out=.", "--grpc_python_out=.", "greeting.proto"],
        tmp_path,
    )
    assert "unary, stream, invalid_argument: OK" in _run([exe, "demo.py"], tmp_path)


@pytest.mark.parametrize("language", ["en", "ru"])
def test_tokio_example(language: str, tmp_path: Path) -> None:
    cargo = os.environ.get("TOKIO_SKILL_CARGO")
    if not cargo:
        pytest.skip("Set TOKIO_SKILL_CARGO to a working cargo executable.")
    _run([cargo, "new", "tokio-worker-lab"], tmp_path)
    project = tmp_path / "tokio-worker-lab"
    _run([cargo, "add", "tokio@=1.54.2", "--features", "macros,rt,sync,time,test-util"], project)
    (project / "src/main.rs").write_text(_source("rust-tokio", language, "rust"), encoding="utf-8")
    assert "7² = 49" in _run([cargo, "run"], project, timeout=120)
    assert "2 passed" in _run([cargo, "test"], project, timeout=120)
