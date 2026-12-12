"""Validate both language exports with the pinned official skills-ref."""

from __future__ import annotations

import os
import subprocess
import sys
import tempfile
from pathlib import Path

from skills_ref import validator

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / ".claude" / "skills"


def main() -> None:
    names = {path.parent.name for path in SOURCE.glob("*/*/SKILL.md")}
    if not names:
        raise SystemExit("No source skills")
    with tempfile.TemporaryDirectory(prefix="agent-skills-reference-") as work:
        for language in ("en", "ru"):
            target = Path(work) / language
            subprocess.run(
                [
                    sys.executable, "-m", "claude_skills.cli", "export",
                    "--dir", str(SOURCE), "--target", str(target), "--language", language,
                ],
                cwd=work,
                env=os.environ.copy(),
                check=True,
            )
            exported = {file.parent.name for file in target.glob("*/SKILL.md")}
            if names != exported:
                raise SystemExit(f"Missing or unexpected {language} exports: {sorted(names ^ exported)}")
            failures = {
                name: errors for name in sorted(exported)
                if (errors := validator.validate(target / name))
            }
            if failures:
                for name, errors in failures.items():
                    print(f"{language}/{name}: {errors}", file=sys.stderr)
                raise SystemExit(f"Reference validation failed for {len(failures)} {language} exports")
            print(f"Official skills-ref passed: {len(exported)} {language} exports")


if __name__ == "__main__":
    main()
