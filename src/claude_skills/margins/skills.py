"""Select local allowlisted skill documents; return data, never execute them."""
from __future__ import annotations

import re
from collections.abc import Sequence
from dataclasses import dataclass
from pathlib import Path

_SLUG = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")


@dataclass(frozen=True)
class SkillSpec:
    name: str
    category: str
    keywords: tuple[str, ...]


@dataclass(frozen=True)
class LoadedSkill:
    name: str
    locale: str
    text: str


def load_skills(root: Path, task: str, allowlist: Sequence[SkillSpec], *,
                locale: str = "en", limit: int = 2, budget_bytes: int = 48_000) -> tuple[LoadedSkill, ...]:
    if locale not in {"en", "ru"} or not 0 <= limit <= 10 or not 0 <= budget_bytes <= 1_000_000:
        raise ValueError("invalid skill budget or locale")
    root = root.resolve(strict=True)
    if not root.is_dir():
        raise ValueError("skills root must be a directory")
    tokens = set(re.findall(r"[^\W_]+", task.casefold()))
    candidates = []
    for spec in allowlist:
        if not _SLUG.fullmatch(spec.name) or not _SLUG.fullmatch(spec.category):
            raise ValueError("invalid skill slug")
        terms = {term.casefold() for term in spec.keywords}
        if score := len(terms & tokens):
            candidates.append((-score, spec.category, spec.name))
    found: list[LoadedSkill] = []
    remaining = budget_bytes
    for _, category, name in sorted(set(candidates)):
        if len(found) >= limit or remaining <= 0:
            break
        for lang in (("ru", "en") if locale == "ru" else ("en",)):
            candidate = root / category / name / ("SKILL.ru.md" if lang == "ru" else "SKILL.md")
            path = candidate.resolve()
            if path != candidate or not path.is_relative_to(root) or not path.is_file():
                continue
            with path.open("rb") as handle:
                payload = handle.read(remaining + 1)
            if len(payload) > remaining:
                continue
            found.append(LoadedSkill(name, lang, payload.decode("utf-8")))
            remaining -= len(payload)
            break
    return tuple(found)
