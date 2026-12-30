"""Tests for catalog builder."""

from __future__ import annotations

import json
import os
from pathlib import Path

import pytest

from claude_skills.catalog import CatalogBuilder


class TestCatalogBuilder:
    @pytest.fixture
    def builder(self, tmp_path: Path):
        skills_dir = tmp_path / ".claude" / "skills" / "qa" / "test-skill"
        skills_dir.mkdir(parents=True)
        en_skill = skills_dir / "SKILL.md"
        en_skill.write_text(
            "---\n"
            "name: test-skill\n"
            "description: A test skill\n"
            "category: qa\n"
            "tags: [testing, automation]\n"
            "models: [sonnet, opus]\n"
            "version: 1.0.0\n"
            "created: 2026-01-01\n"
            "---\n"
            "# Test Skill\n\n"
            "Quick Start section content\n\n"
            "Validation section content\n"
        )
        ru_skill = skills_dir / "SKILL.ru.md"
        ru_skill.write_text(
            "---\n"
            "name: test-skill\n"
            "description: Тестовый навык\n"
            "category: qa\n"
            "tags: [testing, russian]\n"
            "models: [sonnet, opus]\n"
            "version: 1.0.0\n"
            "language: ru\n"
            "original: test-skill\n"
            "---\n"
            "# Тестовый навык\n"
        )
        return CatalogBuilder(root=tmp_path)

    def test_saved_bytes_match_returned_utf8_on_all_platforms(self, builder: CatalogBuilder, tmp_path: Path):
        target = tmp_path / "catalog.json"
        text = builder.to_json(builder.build_catalog(), target)
        assert target.read_bytes() == text.encode("utf-8")

    def test_scan_returns_skills(self, builder: CatalogBuilder):
        skills = builder.scan()
        assert len(skills) == 1
        assert skills[0].name == "test-skill"
        assert skills[0].category == "qa"
        assert skills[0].tags == ["testing", "automation"]
        assert skills[0].has_ru

    def test_build_catalog(self, builder: CatalogBuilder):
        catalog = builder.build_catalog()
        assert catalog.metadata.total_skills == 1
        assert catalog.metadata.total_ru == 1
        assert "qa" in catalog.metadata.domains
        assert catalog.skills[0].description == "A test skill"

    def test_to_json(self, builder: CatalogBuilder):
        catalog = builder.build_catalog()
        text = builder.to_json(catalog)
        data = json.loads(text)
        assert data["metadata"]["total_skills"] == 1
        assert len(data["skills"]) == 1
        assert data["skills"][0]["name"] == "test-skill"
        assert data["skills"][0]["tags"] == ["testing", "automation"]

    def test_to_json_writes_file(self, builder: CatalogBuilder, tmp_path: Path):
        catalog = builder.build_catalog()
        out = tmp_path / "catalog.json"
        builder.to_json(catalog, path=out)
        assert out.exists()
        data = json.loads(out.read_text(encoding="utf-8"))
        assert data["metadata"]["total_skills"] == 1

    def test_from_json(self, builder: CatalogBuilder, tmp_path: Path):
        catalog_in = builder.build_catalog()
        path = tmp_path / "catalog.json"
        builder.to_json(catalog_in, path=path)
        catalog_out = CatalogBuilder.from_json(path)
        assert catalog_out.metadata.total_skills == 1
        assert catalog_out.skills[0].name == "test-skill"

    def test_scan_skips_missing_frontmatter(self, tmp_path: Path):
        skills_dir = tmp_path / ".claude" / "skills" / "qa" / "no-fm"
        skills_dir.mkdir(parents=True)
        (skills_dir / "SKILL.md").write_text("# No frontmatter here\ncontent")
        builder = CatalogBuilder(root=tmp_path)
        skills = builder.scan()
        assert len(skills) == 0
        assert builder.skipped == ["qa/no-fm/SKILL.md"]

    def test_parse_list_from_yaml_list(self, builder: CatalogBuilder):
        result = builder._parse_list(["a", "b", "c"])
        assert result == ["a", "b", "c"]

    def test_parse_list_from_string(self, builder: CatalogBuilder):
        result = builder._parse_list("[a, b, c]")
        assert result == ["a", "b", "c"]

    def test_parse_list_empty(self, builder: CatalogBuilder):
        assert builder._parse_list([]) == []
        assert builder._parse_list("") == []
        assert builder._parse_list("[]") == []

    def test_parse_list_non_string_value(self, builder: CatalogBuilder):
        assert builder._parse_list(42) == []
        assert builder._parse_list(None) == []

    def test_unreadable_frontmatter_skipped(self, tmp_path: Path):
        skills_dir = tmp_path / ".claude" / "skills" / "qa" / "bad-enc"
        skills_dir.mkdir(parents=True)
        (skills_dir / "SKILL.md").write_bytes(b"\xff\xfe\x00\xff not valid utf-8")
        builder = CatalogBuilder(root=tmp_path)
        skills = builder.scan()
        assert len(skills) == 0

    def test_missing_directory(self, tmp_path: Path):
        builder = CatalogBuilder(root=tmp_path)
        skills = builder.scan()
        assert skills == []


class TestCatalogBuilderDuplicate:
    def test_scan_deduplicates(self, tmp_path: Path):
        dir1 = tmp_path / ".claude" / "skills" / "qa" / "same-name"
        dir1.mkdir(parents=True)
        (dir1 / "SKILL.md").write_text(
            "---\nname: same-name\ndescription: First\ncategory: qa\ntags: []\nmodels: []\nversion: 1.0.0\n---\nContent"
        )
        dir2 = tmp_path / ".claude" / "skills" / "ai" / "same-name"
        dir2.mkdir(parents=True)
        (dir2 / "SKILL.md").write_text(
            "---\nname: same-name\ndescription: Second\ncategory: ai\ntags: []\nmodels: []\nversion: 1.0.0\n---\nContent"
        )
        builder = CatalogBuilder(root=tmp_path)
        skills = builder.scan()
        assert len(skills) == 1
        # sorted order: ai/same-name wins, qa/same-name is reported, not dropped silently
        assert skills[0].category == "ai"
        assert builder.duplicates == ["same-name (qa/same-name/SKILL.md)"]

    def test_from_json_rejects_nameless_entry(self, tmp_path: Path):
        path = tmp_path / "catalog.json"
        path.write_text(
            json.dumps({"metadata": {}, "skills": [{"description": "no name here"}]}),
            encoding="utf-8",
        )
        with pytest.raises(ValueError, match="no 'name'"):
            CatalogBuilder.from_json(path)


def test_canonical_skill_path_variants() -> None:
    from claude_skills.catalog import canonical_skill_path

    # абсолютный путь с другой машины (утечка в опубликованном каталоге)
    assert canonical_skill_path(Path("D:/skills/.claude/skills/ai/fastapi/SKILL.md")) == (
        ".claude/skills/ai/fastapi/SKILL.md"
    )
    # обычный относительный путь из корня библиотеки
    assert canonical_skill_path(Path(".claude/skills/ai/fastapi/SKILL.md")) == (
        ".claude/skills/ai/fastapi/SKILL.md"
    )
    # кастомный каталог без маркера — путь не искажаем
    assert canonical_skill_path(Path("custom/dir/SKILL.md")) == "custom/dir/SKILL.md"


@pytest.mark.parametrize(("field", "bad_yaml"), [
    ("name", "[example]"), ("name", "null"), ("name", "false"),
    ("name", "''"), ("description", "true"), ("category", "[qa]"),
])
def test_malformed_text_fields_do_not_abort_catalog_or_validation(
    tmp_path: Path, field: str, bad_yaml: str,
) -> None:
    from claude_skills.models import Severity
    from claude_skills.validator import ValidationPipeline

    root = tmp_path / ".claude" / "skills"
    fields = {"name": "bad", "description": "Example", "category": "qa"}
    fields[field] = bad_yaml
    metadata = "\n".join(f"{key}: {value}" for key, value in fields.items())
    bad = root / "qa" / "bad" / "SKILL.md"
    good = root / "qa" / "good" / "SKILL.md"
    for path, frontmatter in [(bad, metadata), (good, "name: good\ndescription: Example\ncategory: qa")]:
        path.parent.mkdir(parents=True)
        path.write_text(
            f"---\n{frontmatter}\ntags: []\nmodels: []\nversion: 1.0.0\n---\n"
            "## Quick Start\nContent.\n## Validation\nContent.\n",
            encoding="utf-8",
        )

    builder = CatalogBuilder(root=tmp_path)
    assert [skill.name for skill in builder.build_catalog().skills] == ["good"]
    assert builder.skipped == ["qa/bad/SKILL.md"]
    results = ValidationPipeline(root).run_all()
    assert any(r.severity == Severity.ERROR and r.code == "E021" and field in r.message
               for r in results["qa/bad"])
    assert not any(r.severity == Severity.ERROR for r in results["qa/good"])


def test_from_json_rejects_invalid_text_fields(tmp_path: Path) -> None:
    catalog = tmp_path / "catalog.json"
    catalog.write_text(json.dumps({"metadata": {}, "skills": [
        {"name": "example", "description": ["bad"], "category": "qa"}
    ]}), encoding="utf-8")
    with pytest.raises(ValueError, match="invalid text fields: description"):
        CatalogBuilder.from_json(catalog)

@pytest.mark.parametrize("payload", [
    [],
    {"metadata": []},
    {"metadata": {"total_skills": "2"}},
    {"metadata": {"domains": "qa"}},
    {"metadata": {"bilingual": 1}},
    {"skills": None},
    {"skills": [{"name": "same"}, {"name": "same"}]},
    {"skills": [{"name": "example", "path": []}]},
    {"skills": [{"name": "example", "languages": "en"}]},
    {"skills": [{"name": "example", "has_ru": "false"}]},
])
def test_from_json_rejects_ambiguous_or_wrongly_typed_catalog_records(tmp_path: Path, payload) -> None:
    catalog = tmp_path / "catalog.json"
    catalog.write_text(json.dumps(payload), encoding="utf-8")
    with pytest.raises(ValueError, match="catalog"):
        CatalogBuilder.from_json(catalog)


@pytest.mark.parametrize("metadata", [
    {"total_skills": 2},
    {"total_ru": 1},
    {"domains": ["other"]},
    {"schema_version": "999.0"},
])
def test_from_json_rejects_inconsistent_catalog_metadata(tmp_path: Path, metadata) -> None:
    path = tmp_path / "catalog.json"
    path.write_text(json.dumps({"metadata": metadata, "skills": [
        {"name": "example", "category": "qa"}
    ]}), encoding="utf-8")
    with pytest.raises(ValueError, match="catalog"):
        CatalogBuilder.from_json(path)


def test_from_json_derives_missing_catalog_metadata(tmp_path: Path) -> None:
    path = tmp_path / "catalog.json"
    path.write_text(json.dumps({"skills": [
        {"name": "example", "category": "qa", "has_ru": True, "languages": ["en", "ru"]}
    ]}), encoding="utf-8")
    loaded = CatalogBuilder.from_json(path)
    assert loaded.metadata.total_skills == 1
    assert loaded.metadata.total_ru == 1
    assert loaded.metadata.domains == ["qa"]


def test_to_json_derives_summary_for_caller_created_catalog(tmp_path: Path) -> None:
    from claude_skills.models import Catalog, Skill

    builder = CatalogBuilder(root=tmp_path)
    row = Skill("example", "Example", "qa", [], [], "1.0.0", Path("example/SKILL.md"))
    catalog = Catalog(skills=[row])
    out = tmp_path / "catalog.json"
    builder.to_json(catalog, path=out)
    loaded = CatalogBuilder.from_json(out)
    assert loaded.metadata.total_skills == 1
    assert loaded.metadata.domains == ["qa"]
    assert loaded.skills[0].name == "example"
    assert catalog.metadata.total_skills == 0  # serialization must not mutate inputs


def test_failed_catalog_commit_preserves_previous_file(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    from claude_skills.models import Catalog

    out = tmp_path / "catalog.json"
    original = '{"metadata": {}, "skills": []}'
    out.write_text(original, encoding="utf-8")
    write_text = Path.write_text
    replace_file = os.replace

    def interrupted_direct_write(self, text, *args, **kwargs):
        if self == out:
            write_text(self, "{", encoding="utf-8")
            raise OSError("fixture write interruption")
        return write_text(self, text, *args, **kwargs)

    def interrupted_replace(source, destination, *args, **kwargs):
        if Path(destination) == out:
            raise OSError("fixture commit interruption")
        return replace_file(source, destination, *args, **kwargs)

    with monkeypatch.context() as patch:
        patch.setattr(Path, "write_text", interrupted_direct_write)
        patch.setattr(os, "replace", interrupted_replace)
        with pytest.raises(OSError, match="fixture"):
            CatalogBuilder(root=tmp_path).to_json(Catalog(), path=out)

    assert out.read_text(encoding="utf-8") == original
    assert list(tmp_path.iterdir()) == [out]


@pytest.mark.parametrize("malformed", ["schema", "duplicate"])
def test_writer_refuses_catalog_that_its_reader_would_reject(tmp_path: Path, malformed: str) -> None:
    from claude_skills.models import Catalog, CatalogMetadata, Skill

    builder = CatalogBuilder(root=tmp_path)
    out = tmp_path / "catalog.json"
    builder.to_json(Catalog(), path=out)
    original = out.read_text(encoding="utf-8")
    row = Skill("example", "Example", "qa", [], [], "1.0.0", Path("example/SKILL.md"))
    invalid = (Catalog(metadata=CatalogMetadata(schema_version="999.0"), skills=[row])
               if malformed == "schema" else Catalog(skills=[row, row]))
    with pytest.raises(ValueError, match="catalog"):
        builder.to_json(invalid, path=out)
    assert out.read_text(encoding="utf-8") == original
    assert CatalogBuilder.from_json(out).skills == []
