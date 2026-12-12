"""Verify the portable export without requiring an agent account."""

from pathlib import Path

import pytest
from click.testing import CliRunner

from claude_skills.cli import cli
from claude_skills.models import parse_frontmatter
from claude_skills.portable import ExportError, export_skills, portable_markdown

SOURCE = Path(__file__).resolve().parents[1] / ".claude" / "skills"


@pytest.mark.parametrize(("language", "filename"), [("en", "SKILL.md"), ("ru", "SKILL.ru.md")])
def test_cli_exports_one_portable_primary_with_correct_body(tmp_path, language, filename):
    target = tmp_path / "portable skills"
    result = CliRunner().invoke(cli, [
        "export", "--name", "pytest", "--language", language,
        "--dir", str(SOURCE), "--target", str(target),
    ])
    assert result.exit_code == 0, result.output
    exported = target / "pytest" / "SKILL.md"
    assert list(exported.parent.iterdir()) == [exported]
    metadata, body, ok = parse_frontmatter(exported.read_text(encoding="utf-8"))
    _, original, _ = parse_frontmatter((SOURCE / "qa" / "pytest" / filename).read_text(encoding="utf-8"))
    assert ok and metadata and set(metadata) == {"name", "description", "metadata"}
    assert metadata["metadata"]["language"] == language
    assert metadata["metadata"]["author"] == "ssrjkk"
    assert original == body


def test_export_preflights_missing_translation_and_does_not_overwrite(tmp_path):
    source = tmp_path / "editorial"
    skill = source / "qa" / "example"
    skill.mkdir(parents=True)
    (skill / "SKILL.md").write_text("---\nname: example\ndescription: Example\n---\nInstructions\n", encoding="utf-8")
    target = tmp_path / "out"
    with pytest.raises(ExportError, match="regular skill file"):
        export_skills(source, target, language="ru")
    assert not target.exists()
    target.mkdir()
    original = target / "notes.txt"
    original.write_text("keep", encoding="utf-8")
    with pytest.raises(ExportError, match="already exists"):
        export_skills(source, target, language="en")
    assert original.read_text(encoding="utf-8") == "keep"


def test_export_rejects_ambiguous_delimiter_and_missing_name():
    with pytest.raises(ExportError, match="delimiter"):
        portable_markdown("---\nname: example\ndescription: Demo --- title\n---\nBody", "example", language="en")
    with pytest.raises(ExportError, match="match"):
        portable_markdown("---\nname: another\ndescription: Demo\n---\nBody", "example", language="en")
