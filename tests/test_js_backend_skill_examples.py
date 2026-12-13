"""Opt-in replays of the actual Deno, GraphQL and NestJS examples in both languages."""
from __future__ import annotations

import os
import re
import subprocess
from pathlib import Path

import pytest

SKILLS = Path(__file__).resolve().parents[1] / ".claude" / "skills" / "backend"


def _extract(skill: str, lang: str, grammar: str) -> tuple[str, str]:
    name = "SKILL.md" if lang == "en" else "SKILL.ru.md"
    text = (SKILLS / skill / name).read_text(encoding="utf-8")
    first, second = (m.group(1) for m in re.finditer(rf"(?ms)^```{grammar}\n(.*?)^```$", text))
    return first, second


def _run(args: list[str], path: Path) -> str:
    p = subprocess.run(args, cwd=path, timeout=45, check=False, capture_output=True, text=True)
    output = p.stdout + p.stderr
    assert p.returncode == 0, output
    return output


@pytest.mark.parametrize("lang", ["en", "ru"])
def test_deno_runtime_example(lang: str, tmp_path: Path) -> None:
    deno = os.environ.get("DENO_SKILL_BINARY")
    if not deno:
        pytest.skip("Set DENO_SKILL_BINARY to a Deno 2 executable.")
    app, tests = _extract("deno-runtime", lang, "typescript")
    (tmp_path / "app.ts").write_text(app, encoding="utf-8")
    (tmp_path / "app_test.ts").write_text(tests, encoding="utf-8")
    _run([deno, "check", "app.ts", "app_test.ts"], tmp_path)
    assert "1 passed" in _run([
        deno, "test", "--no-prompt", "--allow-net=127.0.0.1", "app_test.ts",
    ], tmp_path)


def _link_node_modules(tmp_path: Path, dependency: str) -> None:
    path = os.environ.get("JS_BACKEND_SKILL_NODE_MODULES")
    if not path:
        pytest.skip("Set JS_BACKEND_SKILL_NODE_MODULES to a directory with the documented Node dependencies.")
    modules = Path(path).resolve()
    assert (modules / dependency).is_dir(), f"Missing {dependency} in {modules}."
    (tmp_path / "node_modules").symlink_to(modules, target_is_directory=True)


@pytest.mark.parametrize("lang", ["en", "ru"])
def test_graphql_example(lang: str, tmp_path: Path) -> None:
    _link_node_modules(tmp_path, "graphql")
    app, tests = _extract("graphql", lang, "javascript")
    (tmp_path / "app.mjs").write_text(app, encoding="utf-8")
    (tmp_path / "app.test.mjs").write_text(tests, encoding="utf-8")
    assert "# pass 1" in _run(["node", "--test", "--test-reporter=tap", "app.test.mjs"], tmp_path)


@pytest.mark.parametrize("lang", ["en", "ru"])
def test_nestjs_example(lang: str, tmp_path: Path) -> None:
    _link_node_modules(tmp_path, "@nestjs/core")
    app, tests = _extract("nestjs", lang, "typescript")
    (tmp_path / "app.ts").write_text(app, encoding="utf-8")
    (tmp_path / "app.test.ts").write_text(tests, encoding="utf-8")
    _run([
        "node", "node_modules/typescript/bin/tsc", "--target", "ES2022", "--module", "Node16",
        "--experimentalDecorators", "--emitDecoratorMetadata", "--strict", "--outDir", "dist",
        "app.ts", "app.test.ts",
    ], tmp_path)
    assert "# pass 1" in _run(["node", "--test", "--test-reporter=tap", "dist/app.test.js"], tmp_path)
