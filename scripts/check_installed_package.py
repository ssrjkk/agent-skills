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
        if not installed.is_relative_to(root / "env"):
            raise RuntimeError(f"Package was imported from outside the smoke environment: {installed}")

        bundled = installed.parent / "_bundled_skills"
        source = ROOT / ".claude" / "skills"
        expected = {file.relative_to(source): file for file in source.glob("*/*/SKILL*.md") if file.name in {"SKILL.md", "SKILL.ru.md"}}
        actual = {file.relative_to(bundled) for file in bundled.glob("*/*/SKILL*.md")}
        if not expected or actual != set(expected):
            raise RuntimeError(f"Bundled skills differ: {len(actual)} files, expected {len(expected)}")
        for relative, original in expected.items():
            if (bundled / relative).read_bytes() != original.read_bytes():
                raise RuntimeError(f"Installed asset differs from its source: {relative}")

        agent = bins / f"agent-skills{suffix}"
        target = work / "demo skills"
        run(agent, "stats", "--json", "stats.json")
        stats = json.loads((work / "stats.json").read_text(encoding="utf-8"))
        if stats["total_skills"] * 2 != len(expected) or stats["total_ru"] != stats["total_skills"]:
            raise RuntimeError(f"Installed catalog statistics are incomplete: {stats}")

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
        run(bins / f"margins{suffix}", "--help")
        if (home / ".claude").exists() or (work / ".claude").exists():
            raise RuntimeError("Explicit install target unexpectedly wrote to a default agent directory")
        print(f"{archive.name}: {len(actual)} bundled files; search, bilingual installs and margins CLI passed")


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
