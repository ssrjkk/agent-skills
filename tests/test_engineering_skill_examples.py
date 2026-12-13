"""Exercise exact bilingual examples without dependencies, servers, or remotes."""

import ast
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

ENGINEERING = Path(__file__).resolve().parents[1] / ".claude/skills/engineering"


def _blocks(skill: str, lang: str, runtime: str) -> list[str]:
    filename = "SKILL.md" if lang == "en" else "SKILL.ru.md"
    text = (ENGINEERING / skill / filename).read_text(encoding="utf-8")
    return [
        m.group(1) for m in re.finditer(rf"^```{runtime}\n(.*?)^```$", text, re.M | re.S)
    ]


def _run(
    args: list[str], cwd: Path, env: dict[str, str] | None = None
) -> subprocess.CompletedProcess[str]:
    result = subprocess.run(
        args, cwd=cwd, env=env, capture_output=True, text=True, check=False, timeout=20
    )
    assert result.returncode == 0, result.stdout + result.stderr
    return result


@pytest.mark.parametrize("lang", ["en", "ru"])
def test_clean_architecture_preserves_dependencies_and_rules(lang: str, tmp_path: Path) -> None:
    sources = {}
    for block in _blocks("clean-architecture", lang, "python"):
        filename, _, _ = block.partition("\n")
        sources[filename.removeprefix("# ")] = block
    assert set(sources) == {"application.py", "domain.py", "test_ordering.py"}
    for filename, source in sources.items():
        (tmp_path / filename).write_text(source, encoding="utf-8")

    for module, allowed in (("application.py", {"typing", "domain"}), ("domain.py", {"dataclasses"})):
        tree = ast.parse(sources[module])
        imports: set[str | None] = set()
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                imports.update(alias.name for alias in node.names)
            elif isinstance(node, ast.ImportFrom):
                assert node.level == 0
                imports.add(node.module)
        assert imports <= allowed
    _run([sys.executable, "-m", "unittest", "-v", "test_ordering"], tmp_path)


@pytest.mark.parametrize("lang", ["en", "ru"])
def test_git_workflow_reverts_without_rewriting_history(lang: str, tmp_path: Path) -> None:
    if not (shutil.which("bash") and shutil.which("git")):
        pytest.skip("the Git skill example needs Git 2.28+ and Bash")
    example, inspect = _blocks("git-workflow", lang, "bash")
    empty_template = tmp_path / "template"
    empty_template.mkdir()
    empty_config = tmp_path / "empty.gitconfig"
    empty_config.touch()
    repo = tmp_path / "sandbox"
    repo.mkdir()
    env = {key: value for key, value in os.environ.items() if not key.startswith("GIT_")}
    env.update(
        GIT_CONFIG_NOSYSTEM="1",
        GIT_CONFIG_GLOBAL=str(empty_config),
        GIT_TEMPLATE_DIR=str(empty_template),
    )
    _run(["bash", "-eu", "-c", example], repo, env)
    assert _run(["bash", "-eu", "-c", inspect], repo, env).stdout == "baseline\n"
    assert _run(["git", "rev-list", "--count", "main"], repo, env).stdout.strip() == "3"
    assert _run(["git", "show", "feat/edit:example.txt"], repo, env).stdout == "changed\n"
    assert _run(["git", "remote"], repo, env).stdout == ""


@pytest.mark.parametrize("lang", ["en", "ru"])
def test_system_design_capacity_and_error_budget_example(lang: str, tmp_path: Path) -> None:
    (source,) = _blocks("system-design", lang, "python")
    (tmp_path / "capacity.py").write_text(source, encoding="utf-8")
    assert _run([sys.executable, "capacity.py"], tmp_path).stdout.splitlines() == [
        "average writes/s: 50",
        "retained payload GB: 30.24",
        "online copy payload GB: 90.72",
        "allowed errors: 1000",
    ]
