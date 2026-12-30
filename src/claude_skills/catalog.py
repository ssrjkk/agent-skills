from __future__ import annotations

import contextlib
import json
import os
import re
import stat
import tempfile
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from claude_skills.models import Catalog, CatalogMetadata, Skill, invalid_text_fields, parse_frontmatter


def canonical_skill_path(path: Path) -> str:
    """Путь скилла от корня библиотеки (".claude/skills/...").

    Каталог публикуется как registry: пути не должны зависеть от того,
    из какого каталога и на какой машине его сгенерировали.
    """
    pos = path.as_posix()
    marker = ".claude/skills/"
    idx = pos.find(marker)
    return pos[idx:] if idx >= 0 else pos


class CatalogBuilder:
    BASE = ".claude/skills"

    def __init__(self, root: Path | None = None, base: str | None = None):
        self.root = Path(root or os.getcwd())
        self.base = base or self.BASE
        self.skills_dir = self.root / self.base
        # Non-fatal input problems, surfaced by CLI commands instead of
        # silently dropping skills (see scan): paths that failed to parse
        # and duplicate frontmatter names (first occurrence wins).
        self.skipped: list[str] = []
        self.duplicates: list[str] = []

    def scan(self) -> list[Skill]:
        skills: list[Skill] = []
        seen: set[str] = set()
        self.skipped = []
        self.duplicates = []

        for sk_path in sorted(self.skills_dir.rglob("SKILL.md")):
            rel = sk_path.relative_to(self.skills_dir).as_posix()
            meta = self._parse_frontmatter(sk_path)
            if not meta or "name" not in meta or invalid_text_fields(meta):
                self.skipped.append(rel)
                continue

            name = meta["name"]
            if name in seen:
                self.duplicates.append(f"{name} ({rel})")
                continue
            seen.add(name)

            ru_path = sk_path.parent / "SKILL.ru.md"
            has_ru = ru_path.exists()

            skill = Skill(
                name=name,
                description=meta.get("description", ""),
                category=meta.get("category", ""),
                tags=self._parse_list(meta.get("tags", [])),
                models=self._parse_list(meta.get("models", [])),
                version=str(meta.get("version", "1.0.0")),
                path=sk_path,
                languages=["en", "ru"] if has_ru else ["en"],
                has_ru=has_ru,
                created=str(meta.get("created", "")),
                updated=str(meta.get("updated", "")),
            )
            skills.append(skill)

        return skills

    def build_catalog(self) -> Catalog:
        skills = self.scan()
        domains = sorted({s.category for s in skills})
        now = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

        metadata = CatalogMetadata(
            schema_version="3.0",
            generated_at=now,
            total_skills=len(skills),
            total_ru=sum(1 for s in skills if s.has_ru),
            domains=domains,
            bilingual=True,
        )
        return Catalog(metadata=metadata, skills=skills)

    def to_json(self, catalog: Catalog, path: Path | None = None) -> str:
        # Catalogs can be constructed and edited by SDK callers. Serialize a
        # truthful summary from the rows without mutating their Catalog.
        data = {
            "metadata": {
                "schema_version": catalog.metadata.schema_version,
                "generated_at": catalog.metadata.generated_at,
                "total_skills": len(catalog.skills),
                "total_ru": sum(1 for skill in catalog.skills if skill.has_ru),
                "domains": sorted({skill.category for skill in catalog.skills}),
                "bilingual": catalog.metadata.bilingual,
            },
            "skills": [
                {
                    "name": s.name,
                    "description": s.description,
                    "category": s.category,
                    "tags": s.tags,
                    "models": s.models,
                    "version": s.version,
                    "path": self.registry_path(s.path),
                    "languages": s.languages,
                    "has_ru": s.has_ru,
                    "created": s.created or "",
                    "updated": s.updated or "",
                }
                for s in catalog.skills
            ],
        }
        # One validation contract for both directions: do not replace a usable
        # catalog with a serialization that our reader cannot deserialize.
        self._from_payload(data)
        text = json.dumps(data, indent=2, ensure_ascii=False)
        if path:
            # Never truncate the last good catalog if a write or replacement
            # fails. A sibling temporary file makes the commit atomic.
            target = path.resolve()
            fd, tmp_name = tempfile.mkstemp(prefix=f".{target.name}-", suffix=".tmp", dir=target.parent)
            try:
                with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as stream:
                    stream.write(text)
                if target.exists():
                    os.chmod(tmp_name, stat.S_IMODE(target.stat().st_mode))
                os.replace(tmp_name, target)
            except BaseException:
                with contextlib.suppress(OSError):
                    Path(tmp_name).unlink()
                raise
        return text

    def registry_path(self, path: Path) -> str:
        if path.is_relative_to(self.skills_dir):
            return (Path(self.BASE) / path.relative_to(self.skills_dir)).as_posix()
        return canonical_skill_path(path)

    def _parse_frontmatter(self, filepath: Path) -> dict[str, Any] | None:
        try:
            content = filepath.read_text(encoding="utf-8")
            frontmatter, _, ok = parse_frontmatter(content)
            return frontmatter if ok else None
        except (OSError, UnicodeDecodeError):
            return None

    @staticmethod
    def _parse_list(value: Any) -> list[str]:
        if isinstance(value, list):
            return [str(v).strip() for v in value if v]
        if isinstance(value, str):
            cleaned = value.strip().strip("[]").strip()
            if not cleaned:
                return []
            return [v.strip().strip("\"'") for v in re.split(r"[\s,]+", cleaned) if v.strip()]
        return []

    @staticmethod
    def from_json(path: Path) -> Catalog:
        return CatalogBuilder._from_payload(json.loads(path.read_text(encoding="utf-8")))

    @staticmethod
    def _from_payload(data: Any) -> Catalog:
        if not isinstance(data, dict):
            raise ValueError("catalog must be a JSON object")
        meta = data.get("metadata", {})
        if not isinstance(meta, dict):
            raise ValueError("catalog metadata must be an object")
        if (
            any(not isinstance(meta.get(k, ""), str) for k in ("schema_version", "generated_at"))
            or any(type(meta.get(k, 0)) is not int or meta.get(k, 0) < 0 for k in ("total_skills", "total_ru"))
            or not isinstance(meta.get("domains", []), list)
            or any(not isinstance(domain, str) for domain in meta.get("domains", []))
            or type(meta.get("bilingual", True)) is not bool
        ):
            raise ValueError("catalog metadata contains invalid field types")
        metadata = CatalogMetadata(
            schema_version=meta.get("schema_version", "3.0"),
            generated_at=meta.get("generated_at", ""),
            total_skills=meta.get("total_skills", 0),
            total_ru=meta.get("total_ru", 0),
            domains=meta.get("domains", []),
            bilingual=meta.get("bilingual", True),
        )

        rows = data.get("skills", [])
        if not isinstance(rows, list):
            raise ValueError("catalog skills must be an array")
        skills = []
        seen: set[str] = set()
        for i, s in enumerate(rows):
            if not isinstance(s, dict) or not s.get("name"):
                raise ValueError(f"catalog entry #{i} has no 'name': {str(s)[:80]}")
            invalid = invalid_text_fields(s)
            if invalid:
                raise ValueError(f"catalog entry #{i} has invalid text fields: {', '.join(invalid)}")
            if s["name"] in seen:
                raise ValueError(f"catalog entry #{i} has a duplicate name")
            if (
                not isinstance(s.get("path", ""), str)
                or not isinstance(s.get("languages", ["en"]), list)
                or any(not isinstance(lang, str) for lang in s.get("languages", ["en"]))
                or type(s.get("has_ru", False)) is not bool
                or any(s.get(k) is not None and not isinstance(s[k], str) for k in ("created", "updated"))
            ):
                raise ValueError(f"catalog entry #{i} has invalid field types")
            seen.add(s["name"])
            skills.append(
                Skill(
                    name=s["name"],
                description=s.get("description", ""),
                category=s.get("category", ""),
                tags=CatalogBuilder._parse_list(s.get("tags", [])),
                models=CatalogBuilder._parse_list(s.get("models", [])),
                version=str(s.get("version", "1.0.0")),
                path=Path(s.get("path", "")),
                languages=s.get("languages", ["en"]),
                has_ru=s.get("has_ru", False),
                created=s.get("created", ""),
                updated=s.get("updated", ""),
                )
            )
        # Keep absent summary fields backward-compatible; supplied metadata
        # must describe the actual contents rather than silently mislead callers.
        if metadata.schema_version != "3.0":
            raise ValueError("unsupported catalog schema version")
        total_skills = len(skills)
        total_ru = sum(1 for skill in skills if skill.has_ru)
        domains = sorted({skill.category for skill in skills})
        if (
            ("total_skills" in meta and metadata.total_skills != total_skills)
            or ("total_ru" in meta and metadata.total_ru != total_ru)
            or ("domains" in meta and sorted(metadata.domains) != domains)
        ):
            raise ValueError("catalog metadata does not match its skills")
        metadata.total_skills = total_skills
        metadata.total_ru = total_ru
        metadata.domains = domains
        return Catalog(metadata=metadata, skills=skills)
