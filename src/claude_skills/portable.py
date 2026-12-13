"""Export agent-facing SKILL.md files from ssrjkk's editorial library."""

from __future__ import annotations

import re
from pathlib import Path
from typing import Literal

import yaml

from claude_skills.models import parse_frontmatter
from claude_skills.skill_assets import example_files

Language = Literal["en", "ru"]
_SLUG = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")


class ExportError(ValueError):
    """The requested export cannot be created safely."""


def _read_skill(file: Path) -> str:
    if file.is_symlink() or file.resolve() != file or not file.is_file():
        raise ExportError(f"Expected a regular skill file without symlink ancestors: {file}")
    return file.read_text(encoding="utf-8")


def portable_markdown(content: str, name: str, *, language: Language) -> str:
    """Keep the selected instructions, with only Agent Skills frontmatter fields."""
    if not _SLUG.fullmatch(name) or len(name) > 64:
        raise ExportError(f"Invalid portable skill name: {name}")
    source, body, ok = parse_frontmatter(content)
    if not ok or not source or source.get("name") != name:
        raise ExportError(f"Frontmatter name must match the skill directory: {name}")
    description = source.get("description")
    if (not isinstance(description, str) or not description.strip()
            or len(description.strip()) > 1024 or "\n" in description or "\r" in description
            or not body.strip()):
        raise ExportError(f"Expected a single-line description and a nonempty body: {name}")

    metadata: dict[str, str] = {"language": language}
    for key in ("author", "version"):
        value = source.get(key)
        if isinstance(value, (str, int, float)) and not isinstance(value, bool) and str(value).strip():
            metadata[key] = str(value).strip()
    header = yaml.safe_dump(
        {"name": name, "description": description.strip(), "metadata": metadata},
        sort_keys=False, allow_unicode=True, default_flow_style=False, width=4096,
    )
    # The reference parser recognizes the next literal delimiter even within a value.
    if "---" in header:
        raise ExportError(f"Portable metadata must not contain a frontmatter delimiter: {name}")
    return f"---\n{header}---\n\n{body}"


def export_skills(source: Path, target: Path, *, language: Language, name: str | None = None) -> int:
    """Prepare all requested files before creating a new, dedicated export directory."""
    source = source.expanduser().resolve(strict=True)
    if name is not None and (not _SLUG.fullmatch(name) or len(name) > 64):
        raise ExportError(f"Invalid portable skill name: {name}")
    target = target.expanduser()
    # Resolve the parent, not the target: an existing symlink must fail like an existing directory.
    target = target.parent.resolve(strict=True) / target.name
    if target.exists() or target.is_symlink():
        raise ExportError(f"Export target already exists: {target}")
    if target.is_relative_to(source):
        raise ExportError("Export target must be outside the library source tree")

    files: dict[str, tuple[str, dict[Path, bytes]]] = {}
    for primary in sorted(source.glob("*/*/SKILL.md")):
        slug = primary.parent.name
        if name is not None and name != slug:
            continue
        if language == "ru":
            _read_skill(primary)
        local = primary if language == "en" else primary.with_name("SKILL.ru.md")
        if slug in files:
            raise ExportError(f"Duplicate skill name: {slug}")
        try:
            assets = {file.relative_to(primary.parent): file.read_bytes() for file in example_files(primary.parent)}
        except (OSError, ValueError) as error:
            raise ExportError(f"Invalid exercise files for {slug}: {error}") from error
        files[slug] = portable_markdown(_read_skill(local), slug, language=language), assets
    if not files:
        raise ExportError(f"No matching skills found in {source}")

    # Exclusive directory creation preserves an existing installation even if another
    # process creates it after preflight. All input files have been validated by now.
    target.mkdir(exist_ok=False)
    for slug, (text, assets) in files.items():
        folder = target / slug
        folder.mkdir()
        with (folder / "SKILL.md").open("x", encoding="utf-8", newline="\n") as output:
            output.write(text)
        for relative, content in assets.items():
            asset = folder / relative
            asset.parent.mkdir(parents=True, exist_ok=True)
            with asset.open("xb") as asset_output:
                asset_output.write(content)
    return len(files)
