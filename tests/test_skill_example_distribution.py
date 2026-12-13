from __future__ import annotations

import json
from pathlib import Path

import pytest

from claude_skills.portable import ExportError, export_skills
from claude_skills.skill_assets import example_files
from tests.load_scripts import load_script

builder = load_script("build_docs.py")
review = load_script("library_review.py")


def _fake_skill(path: Path) -> Path:
    skill = path / "skills" / "backend" / "toy"
    docs = "---\nname: toy\ndescription: Test exercise\n---\n\n[Valid](./examples/sample.sql)\n"
    skill.mkdir(parents=True)
    (skill / "SKILL.md").write_text(docs, encoding="utf-8")
    (skill / "examples").mkdir()
    (skill / "examples/sample.sql").write_bytes(b"SELECT 1;\n")
    (skill / "examples/ignored.local").write_text("NOT FOR EXPORT", encoding="utf-8")
    return skill


def test_example_links_use_git_source_and_never_convert_paths_outside_lesson(tmp_path: Path) -> None:
    skill = _fake_skill(tmp_path)
    body = (
        "[Good](./examples/sample.sql) [Missing](./examples/missing.sql) "
        "[Traversal](./examples/../SKILL.md) [Wrong scheme](javascript:ignored)"
    )
    html = builder.render_skill_body(body, builder._skill_example_links(body, skill / "SKILL.md", "backend", "toy"))
    assert 'href="https://github.com/ssrjkk/agent-skills/blob/main/.claude/skills/backend/toy/examples/sample.sql"' in html
    assert html.count("href=") == 1
    assert "[Missing]" in html and "[Traversal]" in html


def test_export_materializes_manifest_and_only_declared_examples(tmp_path: Path) -> None:
    skill = _fake_skill(tmp_path)
    (skill / "examples/manifest.txt").write_text("sample.sql\n", encoding="utf-8")
    target = tmp_path / "export"
    assert export_skills(tmp_path / "skills", target, name="toy", language="en") == 1
    assert (target / "toy/examples/sample.sql").read_bytes() == b"SELECT 1;\n"
    assert (target / "toy/examples/manifest.txt").is_file()
    assert not (target / "toy/examples/ignored.local").exists()


@pytest.mark.parametrize("manifest", ["../other.sql\n", "sample.sql\nSAMPLE.SQL\n", "missing.sql\n", "", "manifest.txt\n"])
def test_invalid_assets_fail_before_export_writes(tmp_path: Path, manifest: str) -> None:
    skill = _fake_skill(tmp_path)
    (skill / "examples/manifest.txt").write_text(manifest, encoding="utf-8")
    target = tmp_path / "export"
    with pytest.raises(ExportError, match="Invalid exercise files"):
        export_skills(tmp_path / "skills", target, name="toy", language="en")
    assert not target.exists()


def test_absent_optional_manifest_leaves_current_exports_unchanged(tmp_path: Path) -> None:
    assert example_files(_fake_skill(tmp_path)) == ()


def test_asset_scope_expires_on_changed_exercise(tmp_path: Path) -> None:
    skill = tmp_path / ".claude/skills/backend/toy"
    (skill / "examples").mkdir(parents=True)
    paths = {"en": skill / "SKILL.md", "examples/sample.sql": skill / "examples/sample.sql"}
    for file in paths.values():
        file.write_text("Original", encoding="utf-8")
    manifest = tmp_path / "academy/reviews.json"
    manifest.parent.mkdir()
    report = tmp_path / "docs/audit/proof.md"
    report.parent.mkdir(parents=True)
    report.write_text("Proof", encoding="utf-8")
    record = {"examples": ["examples/sample.sql"], "date": "2026-12-13", "report": "proof.md",
              "run": "offline", "effectiveness": "regression", "scope": {"en": "Scope", "ru": "Scope"},
              "sha256": {key: review.text_hash(path) for key, path in paths.items()}}
    row = {"id": "skill:toy", "domain": "backend", "kind": "skill", "origin": "library", "languages": ["en"]}
    manifest.write_text(json.dumps({"schema": 1, "reviews": {row["id"]: record}}), encoding="utf-8")
    assert review.compile_reviews(tmp_path, [row])["by_id"][row["id"]]["content"] == "reviewed"
    paths["examples/sample.sql"].write_text("Changed", encoding="utf-8")
    stale = review.compile_reviews(tmp_path, [row])["by_id"][row["id"]]
    assert (stale["content"], stale["run"], stale["effectiveness"]) == ("stale", "none", "unmeasured")
