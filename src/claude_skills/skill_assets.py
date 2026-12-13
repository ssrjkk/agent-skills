"""Resolve declared exercise files without bundling generated or private data."""

from __future__ import annotations

import re
from pathlib import Path

_MEMBER = re.compile(r"(?:[A-Za-z0-9_-]+/)*[A-Za-z0-9_-]+(?:\.[A-Za-z0-9_-]+)*")
_MANIFEST = Path("examples/manifest.txt")
_LIMIT = 256 * 1024


def _validated_file(path: Path) -> Path:
    if path.is_symlink() or path.resolve() != path or not path.is_file():
        raise ValueError(f"Expected regular exercise asset without symbolic links: {path}")
    if path.stat().st_size > _LIMIT:
        raise ValueError(f"Exercise asset exceeds 256 KiB: {path}")
    return path


def example_files(skill: Path) -> tuple[Path, ...]:
    """Return only paths in an optional, strictly relative exercise manifest."""
    manifest = skill / _MANIFEST
    if not manifest.exists() and not manifest.is_symlink():
        return ()
    lines = _validated_file(manifest).read_text(encoding="utf-8").splitlines()
    if not 0 < len(lines) <= 32 or len({line.casefold() for line in lines}) != len(lines):
        raise ValueError(f"Expected 1–32 unique manifest members: {manifest}")
    if any(not _MEMBER.fullmatch(line) or line.casefold() == "manifest.txt" for line in lines):
        raise ValueError(f"Invalid exercise asset name: {manifest}")
    return (manifest, *(_validated_file(manifest.parent / line) for line in lines))
