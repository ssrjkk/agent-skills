"""Smoke-test built Agent Skills distributions outside the source checkout.

by ssrjkk
"""

from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import tempfile
import venv
from pathlib import Path
from runpy import run_path

ROOT = Path(__file__).resolve().parents[1]


def check_distribution(archive: Path) -> None:
    archive = archive.resolve(strict=True)
    with tempfile.TemporaryDirectory(prefix="agent-skills-smoke-") as temp:
        root = Path(temp).resolve()
        venv.EnvBuilder(with_pip=True).create(root / "env")
        windows = os.name == "nt"
        bins = root / "env" / ("Scripts" if windows else "bin")
        suffix = ".exe" if windows else ""
        python = bins / f"python{suffix}"
        work = root / "work"
        work.mkdir()
        home = root / "home"
        home.mkdir()
        env = {key: value for key, value in os.environ.items() if not key.upper().startswith("PYTHON")}

        env.update(HOME=str(home), USERPROFILE=str(home))

        def run(*args: str | Path) -> subprocess.CompletedProcess[str]:
            return subprocess.run(args, check=True, cwd=work, env=env, text=True, encoding="utf-8", errors="replace", capture_output=True)

        run(python, "-m", "pip", "install", "--disable-pip-version-check", archive)
        installed = Path(run(python, "-I", "-c", "import claude_skills; print(claude_skills.__file__)").stdout.strip())
        version_match = re.search(
            r'^version = "([^"]+)"$', (ROOT / "pyproject.toml").read_text(encoding="utf-8"), re.MULTILINE
        )
        if version_match is None:
            raise RuntimeError("Missing package version in pyproject.toml")
        expected_version = version_match.group(1)
        versions = run(
            python, "-I", "-c",
            "from importlib.metadata import version; import claude_skills; "
            "print(version('agent-skills-library')); print(claude_skills.__version__)",
        ).stdout.splitlines()
        if versions != [expected_version, expected_version]:
            raise RuntimeError(f"Installed package versions differ: {versions}, expected {expected_version}")
        if not installed.is_relative_to(root / "env"):
            raise RuntimeError(f"Package was imported from outside the smoke environment: {installed}")

        bundled = installed.parent / "_bundled_skills"
        source = ROOT / ".claude" / "skills"
        primary = list(source.glob("*/*/SKILL.md"))
        expected = {file.relative_to(source): file for main in primary for file in (main, main.with_name("SKILL.ru.md"))}
        skill_count = len(primary)
        example_files = run_path(str(ROOT / "src/claude_skills/skill_assets.py"))["example_files"]
        for main in primary:
            for asset in example_files(main.parent):
                expected[asset.relative_to(source)] = asset
        # pip compiles the bundled example .py files when installing the wheel.
        actual = {
            relative for file in bundled.rglob("*") if file.is_file()
            and "__pycache__" not in (relative := file.relative_to(bundled)).parts
        }
        if not expected or actual != set(expected):
            raise RuntimeError(f"Bundled skills differ: {len(actual)} files, expected {len(expected)}")
        for relative, original in expected.items():
            if (bundled / relative).read_bytes() != original.read_bytes():
                raise RuntimeError(f"Installed asset differs from its source: {relative}")

        agent = bins / f"agent-skills{suffix}"
        for executable in (agent, bins / f"claude-skills{suffix}"):
            if not run(executable, "--version").stdout.strip().endswith(f"version {expected_version}"):
                raise RuntimeError(f"Installed {executable.name} reports the wrong version")
        target = work / "demo skills"
        run(agent, "stats", "--json", "stats.json")
        stats = json.loads((work / "stats.json").read_text(encoding="utf-8"))
        if stats["total_skills"] != skill_count or stats["total_ru"] != stats["total_skills"]:
            raise RuntimeError(f"Installed catalog statistics are incomplete: {stats}")

        run(agent, "catalog", "--output", "catalog.json")
        catalog = json.loads((work / "catalog.json").read_text(encoding="utf-8"))
        if catalog["metadata"]["total_skills"] != stats["total_skills"]:
            raise RuntimeError("Installed catalog command selected a different skill source")
        if not all(
            skill["path"] == f".claude/skills/{skill['category']}/{skill['name']}/SKILL.md"
            for skill in catalog["skills"]
        ):
            raise RuntimeError("Installed catalog contains a noncanonical skill path")
        if "all 0 skills" in run(agent, "stale", "--days", "36500").stdout:
            raise RuntimeError("Installed stale command did not find the bundled skills")
        for lang in ("en", "ru"):
            portable = work / f"portable-{lang}"
            run(agent, "export", "--name", "pytest", "--target", portable, "--language", lang)
            primary = (portable / "pytest" / "SKILL.md").read_text(encoding="utf-8")
            header, body = primary.split("\n---\n", 1)
            original = (source / "qa" / "pytest" / ("SKILL.md" if lang == "en" else "SKILL.ru.md"))
            if f"language: {lang}" not in header or not body.endswith(original.read_text(encoding="utf-8").split("\n---\n", 1)[1].lstrip("\n")):
                raise RuntimeError(f"Installed portable export differs from {lang} lesson")

        for category, name in (("qa", "pytest"), ("ai", "margins")):
            output = run(agent, "search", name, "--domain", category).stdout
            plain = re.sub(r"\x1b\[[0-9;]*m", "", output)
            if not re.search(rf"^  [0-9]+\. {re.escape(name)}$", plain, re.MULTILINE):
                raise RuntimeError(f"Installed search did not find {name}: {plain}")
            run(agent, "install", name, "--target", target)
            for file in ("SKILL.md", "SKILL.ru.md"):
                relative = Path(category, name, file)
                if (target / relative).read_bytes() != (bundled / relative).read_bytes():
                    raise RuntimeError(f"CLI installed the wrong asset: {relative}")
        if (bundled / "database/prisma-orm/examples/manifest.txt").exists():
            run(agent, "install", "prisma-orm", "--target", target)
            exercise_export = work / "portable-exercise"
            run(agent, "export", "--name", "prisma-orm", "--target", exercise_export, "--language", "ru")
            for asset in example_files(bundled / "database/prisma-orm"):
                relative = asset.relative_to(bundled / "database/prisma-orm")
                content = asset.read_bytes()
                if (target / "database/prisma-orm" / relative).read_bytes() != content:
                    raise RuntimeError(f"Installer omitted or changed exercise: {relative}")
                if (exercise_export / "prisma-orm" / relative).read_bytes() != content:
                    raise RuntimeError(f"Portable export omitted or changed exercise: {relative}")
        run(bins / f"margins{suffix}", "--help")
        if (home / ".claude").exists() or (work / ".claude").exists():
            raise RuntimeError("Explicit install target unexpectedly wrote to a default agent directory")
        print(f"{archive.name}: {len(actual)} bundled files; catalog, search, bilingual installs and exports, and margins CLI passed")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path, nargs="+")
    for archive in parser.parse_args().archive:
        try:
            check_distribution(archive)
        except subprocess.CalledProcessError as error:
            raise SystemExit(f"{archive.name}: command failed ({error.returncode})\n{error.stdout}\n{error.stderr}") from error


if __name__ == "__main__":
    main()
