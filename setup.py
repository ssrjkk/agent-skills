"""Setuptools build hook for the reviewed bilingual skill assets."""
from pathlib import Path
from runpy import run_path
from shutil import copyfile

from setuptools import setup
from setuptools.command.build_py import build_py


class BuildWithSkills(build_py):
    def run(self):
        super().run()
        # sdist build directories can sit under a Windows 8.3 alias.
        # Canonicalize the checkout root, not individual skill paths:
        # links or junctions inside the source tree must still be rejected.
        source = Path.cwd().resolve() / ".claude" / "skills"
        destination = Path(self.build_lib) / "claude_skills" / "_bundled_skills"
        primaries = sorted(source.glob("*/*/SKILL.md"))
        if not primaries:
            raise RuntimeError("Skill assets missing from source distribution")
        example_files = run_path("src/claude_skills/skill_assets.py")["example_files"]
        for primary in primaries:
            for file in (primary, primary.with_name("SKILL.ru.md"), *example_files(primary.parent)):
                if file.is_symlink() or file.resolve() != file or not file.is_file():
                    raise RuntimeError(f"Expected a regular skill file: {file}")
                target = destination / file.relative_to(source)
                target.parent.mkdir(parents=True, exist_ok=True)
                copyfile(file, target)


setup(cmdclass={"build_py": BuildWithSkills})
