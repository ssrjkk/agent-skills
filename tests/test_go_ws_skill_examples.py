"""Rebuild the exact bilingual Go HTTP and Node WebSocket examples."""
from __future__ import annotations

import os
import re
import subprocess
from pathlib import Path

import pytest

SOURCE = Path(__file__).resolve().parents[1] / ".claude/skills/backend"


def _example(skill: str, lang: str, code_type: str) -> tuple[str, str]:
    name = "SKILL.md" if lang == "en" else "SKILL.ru.md"
    doc = (SOURCE / skill / name).read_text(encoding="utf-8")
    a, b = (m.group(1) for m in re.finditer(rf"(?ms)^```{code_type}\n(.*?)^```$", doc))
    return a, b


def _run(cmd: list[str], cwd: Path, env: dict[str, str] | None = None) -> str:
    result = subprocess.run(cmd, cwd=cwd, env=env, timeout=110, text=True, capture_output=True)
    logs = result.stdout + "\n" + result.stderr
    assert result.returncode == 0, logs
    return logs


@pytest.mark.parametrize("lang", ["en", "ru"])
def test_go_http_contract_from_skill(lang: str, tmp_path: Path) -> None:
    tool = os.environ.get("GO_SKILL_BINARY")
    if not tool:
        pytest.skip("Set GO_SKILL_BINARY to Go 1.22+.")
    env = {**os.environ, "GOCACHE": os.environ.get("GOCACHE", str(tmp_path / "cache")), "GOTOOLCHAIN": "local"}
    app, checks = _example("go-rest-api", lang, "go")
    (tmp_path / "main.go").write_text(app, encoding="utf-8")
    (tmp_path / "main_test.go").write_text(checks, encoding="utf-8")
    _run([tool, "mod", "init", "example.com/quote-lab"], tmp_path, env)
    log = _run([tool, "test", "-v", "./..."], tmp_path, env)
    assert "PASS: TestQuote" in log
    assert len(re.findall(r"(?m)^\s*--- PASS: TestQuote/", log)) == 11


@pytest.mark.parametrize("lang", ["en", "ru"])
def test_websocket_lifecycle_from_skill(lang: str, tmp_path: Path) -> None:
    modules = os.environ.get("WS_SKILL_NODE_MODULES")
    if not modules:
        pytest.skip("Set WS_SKILL_NODE_MODULES to the ws@8 install directory.")
    app, checks = _example("websockets", lang, "javascript")
    (tmp_path / "node_modules").symlink_to(Path(modules).resolve(), target_is_directory=True)
    (tmp_path / "socket-lab.mjs").write_text(app, encoding="utf-8")
    (tmp_path / "socket-lab.test.mjs").write_text(checks, encoding="utf-8")
    assert "# pass 1" in _run(["node", "--test", "--test-reporter=tap", "socket-lab.test.mjs"], tmp_path)
