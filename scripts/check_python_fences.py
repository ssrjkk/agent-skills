#!/usr/bin/env python3
"""Compile Python fences from English and Russian skill docs without executing them."""

from __future__ import annotations

import re
import sys
from collections.abc import Iterator
from pathlib import Path

FENCE = re.compile(r"^( {0,3})(`{3,}|~{3,})(.*)$")
PYTHON_LABELS = {"python", "py", "python3"}


def python_fences(src: str) -> Iterator[tuple[int, str | None]]:
    """Yield start lines and code; None marks an unclosed Python fence."""
    opening = ""
    indent = 0
    start = 0
    is_python = False
    lines: list[str] = []
    for lineno, line in enumerate(src.splitlines(), 1):
        marker = FENCE.match(line)
        if not opening:
            if not marker:
                continue
            padding, opening, info = marker.groups()
            indent = len(padding)
            start = lineno
            label = info.split()
            is_python = bool(label and label[0].casefold() in PYTHON_LABELS)
        elif marker and marker[2].startswith(opening) and not marker[3].strip():
            if is_python:
                yield start, "\n".join(lines)
            opening = ""
            lines = []
        elif is_python:
            leading = len(line) - len(line.lstrip(" "))
            lines.append(line[min(indent, leading):])
    if opening and is_python:
        yield start, None


def check_block(src: str, path: Path) -> list[str]:
    errors = []
    for index, (start, block) in enumerate(python_fences(src), 1):
        heading = f"{path}:{start}: python block #{index}"
        if block is None:
            errors.append(f"{heading}: unclosed code fence")
            continue
        try:
            compile(block, str(path), "exec", dont_inherit=True)
        except SyntaxError as exc:
            errors.append(f"{heading}: {exc.msg} (file line {start + (exc.lineno or 1)})")
    return errors


def check_tree(root: Path) -> tuple[dict[str, int], list[str]]:
    counts = {"en": 0, "ru": 0}
    errors: list[str] = []
    for lang, name in (("en", "SKILL.md"), ("ru", "SKILL.ru.md")):
        for path in sorted(root.rglob(name)):
            try:
                src = path.read_text(encoding="utf-8")
            except (OSError, UnicodeDecodeError) as exc:
                errors.append(f"{path}: cannot read ({exc})")
                continue
            counts[lang] += sum(1 for _ in python_fences(src))
            errors.extend(check_block(src, path))
    for lang, count in counts.items():
        if not count:
            errors.append(f"{root}: no Python blocks found for {lang}")
    return counts, errors


def main() -> int:
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from _console import ensure_utf8_console
    ensure_utf8_console()
    root = Path(__file__).resolve().parent.parent / ".claude" / "skills"
    counts, errors = check_tree(root)
    if errors:
        print(f"Python fence check failed: {len(errors)} issue(s)")
        for error in errors:
            print(f"  {error}")
        return 1
    print(f"Compiled {sum(counts.values())} Python code fences (EN {counts['en']}, RU {counts['ru']}); nothing executed.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
