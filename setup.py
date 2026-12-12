"""Setuptools build hook for the reviewed bilingual skill assets."""
from pathlib import Path
from shutil import copyfile

from setuptools import setup
from setuptools.command.build_py import build_py


class BuildWithSkills(build_py):
    def run(self):
        super().run()
        source = Path(".claude/skills")
        destination = Path(self.build_lib) / "claude_skills" / "_bundled_skills"
        primaries = sorted(source.glob("*/*/SKILL.md"))
        if not primaries:
            raise RuntimeError("Skill assets missing from source distribution")
        for primary in primaries:
            for file in (primary, primary.with_name("SKILL.ru.md")):
                if file.is_symlink() or file.resolve() != file.absolute() or not file.is_file():
                    raise RuntimeError(f"Expected a regular skill file: {file}")
                target = destination / file.relative_to(source)
                target.parent.mkdir(parents=True, exist_ok=True)
                copyfile(file, target)


setup(cmdclass={"build_py": BuildWithSkills})
