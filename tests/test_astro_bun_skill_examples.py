"""Run both exact language examples with opt-in real Astro/Bun tools.

Set ASTRO_SKILL_NODE (absolute Node executable), ASTRO_SKILL_CLI (absolute
installed Astro CLI module), BUN_SKILL_BIN (absolute Bun executable) as applicable.
Astro needs no separate install in the fixture; its temporary source tree
links against the caller's installed toolchain and telemetry is disabled.
"""

import os
import re
import subprocess
from pathlib import Path

import pytest

FRONTEND = Path(__file__).resolve().parents[1] / ".claude/skills/frontend"


def _example(skill: str, lang: str, code_lang: str) -> str:
    name = "SKILL.md" if lang == "en" else "SKILL.ru.md"
    source = (FRONTEND / skill / name).read_text(encoding="utf-8")
    matches = list(re.finditer(rf"^```{code_lang}\n(.*?)^```$", source, re.M | re.S))
    assert len(matches) == 1, (skill, lang, code_lang)
    return matches[0].group(1)


@pytest.mark.parametrize("lang", ["en", "ru"])
def test_astro_content_layer_build_and_reject_invalid_title(lang: str, tmp_path: Path) -> None:
    node = os.environ.get("ASTRO_SKILL_NODE")
    cli = os.environ.get("ASTRO_SKILL_CLI")
    if not (node and cli):
        pytest.skip("set ASTRO_SKILL_NODE and ASTRO_SKILL_CLI to exercise the Astro example")
    astro_manifest = next(
        parent / "package.json"
        for parent in Path(cli).resolve().parents
        if (parent / "package.json").is_file()
    )
    (tmp_path / "package.json").write_text('{"name":"astro-skill-fixture","type":"module"}')
    node_modules = tmp_path / "node_modules"
    node_modules.mkdir()
    (node_modules / "astro").symlink_to(astro_manifest.parent, target_is_directory=True)
    for language, relative in (
        ("typescript", "src/content.config.ts"),
        ("markdown", "src/content/posts/hello.md"),
        ("astro", "src/pages/posts/[slug].astro"),
    ):
        location = tmp_path / relative
        location.parent.mkdir(parents=True, exist_ok=True)
        location.write_text(_example("astro", lang, language), encoding="utf-8")

    env = {**os.environ, "ASTRO_TELEMETRY_DISABLED": "1"}
    command = [node, cli, "build"]
    result = subprocess.run(
        command, cwd=tmp_path, env=env, capture_output=True, text=True, check=False, timeout=90
    )
    output = result.stdout + result.stderr
    assert result.returncode == 0, output
    page = (tmp_path / "dist/posts/hello/index.html").read_text(encoding="utf-8")
    assert "<h1>Hello Astro</h1>" in page
    assert "<strong>rendered Markdown</strong>" in page
    assert "<script" not in page

    post = tmp_path / "src/content/posts/hello.md"
    post.write_text("This post has no frontmatter.\n", encoding="utf-8")
    result = subprocess.run(
        command, cwd=tmp_path, env=env, capture_output=True, text=True, check=False, timeout=90
    )
    output = result.stdout + result.stderr
    assert result.returncode != 0
    assert "InvalidContentEntryDataError" in output and "title" in output, output


@pytest.mark.parametrize("lang", ["en", "ru"])
def test_bun_sqlite_parameters_and_constraint(lang: str, tmp_path: Path) -> None:
    bun = os.environ.get("BUN_SKILL_BIN")
    if not bun:
        pytest.skip("set BUN_SKILL_BIN to exercise the Bun example")
    (tmp_path / "todos.test.ts").write_text(
        _example("bun-runtime", lang, "typescript"), encoding="utf-8"
    )
    result = subprocess.run(
        [bun, "test", "./todos.test.ts"],
        cwd=tmp_path,
        capture_output=True,
        text=True,
        check=False,
        timeout=30,
    )
    output = result.stdout + result.stderr
    assert result.returncode == 0, output
    assert "1 pass" in output, output
