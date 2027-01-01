"""Tests for CLI commands."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import click
import pytest
from click.testing import CliRunner

import claude_skills.cli as cli_mod
from claude_skills.cli import cli


def _strip_ansi(text: str) -> str:
    import re
    return re.sub(r"\x1b\[[0-9;]*m", "", text)


def _make_skill(root: Path, name: str, category: str, description: str = "A test skill", tags: str = "testing, automation") -> Path:
    skill_dir = root / ".claude" / "skills" / category / name
    skill_dir.mkdir(parents=True)
    body = (
        "---\n"
        f"name: {name}\n"
        f"description: {description}\n"
        f"category: {category}\n"
        f"tags: [{tags}]\n"
        "models: [sonnet, opus]\n"
        "version: 1.0.0\n"
        "---\n# Skill\n"
        "## Quick Start\ncode sample\n"
        "## Validation\nrun tests\n"
    )
    (skill_dir / "SKILL.md").write_text(body, encoding="utf-8")
    (skill_dir / "SKILL.ru.md").write_text(body.replace("Quick Start", "Быстрый старт"), encoding="utf-8")
    return skill_dir



class TestCliImport:
    def test_cli_group(self):
        names = sorted(cli.commands.keys())
        assert set(names) == {"stats", "validate", "quality", "search", "catalog", "install", "export", "stale", "conveyors", "margins"}

    def test_cli_help(self):
        import subprocess
        import sys
        result = subprocess.run(
            [sys.executable, "-m", "claude_skills.cli", "--help"],
            capture_output=True, text=True, check=False
        )
        assert result.returncode == 0
        assert result.stdout.count("Made by ssrjkk.") == 1
        for name in ("stats", "validate", "quality", "search", "catalog", "install", "stale"):
            assert name in result.stdout


def test_bundle_is_used_outside_a_project_but_explicit_paths_win(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    bundled_root = tmp_path / "distribution"
    _make_skill(bundled_root, "bundled-demo", "qa")
    neutral_bundle = bundled_root / "_bundled_skills"
    (bundled_root / ".claude" / "skills").rename(neutral_bundle)
    monkeypatch.setattr(cli_mod, "_bundled_skills_dir", lambda: neutral_bundle)
    work = tmp_path / "work"
    work.mkdir()
    monkeypatch.chdir(work)
    runner = CliRunner()

    search = runner.invoke(cli, ["search", "bundled-demo"])
    assert search.exit_code == 0
    assert "1. bundled-demo" in _strip_ansi(search.output)
    stats_file = work / "stats.json"
    assert runner.invoke(cli, ["stats", "--json", str(stats_file)]).exit_code == 0
    stats = json.loads(stats_file.read_text(encoding="utf-8"))
    assert stats["total_ru"] == stats["total_skills"] == 1

    assert runner.invoke(cli, ["catalog"]).exit_code == 0
    catalog = json.loads((work / "skills_catalog.json").read_text(encoding="utf-8"))
    assert catalog["skills"][0]["path"] == ".claude/skills/qa/bundled-demo/SKILL.md"
    stale = runner.invoke(cli, ["stale"])
    assert stale.exit_code == 0 and "bundled-demo" in stale.output

    empty = tmp_path / "empty"
    empty.mkdir()
    before = (work / "skills_catalog.json").read_bytes()
    result = runner.invoke(cli, ["catalog", "--dir", str(empty)])
    assert result.exit_code != 0 and "No skills found" in result.output
    assert (work / "skills_catalog.json").read_bytes() == before

    missing = runner.invoke(cli, ["search", "bundled-demo", "--dir", "no-such-directory"])
    assert missing.exit_code != 0
    assert "Skills directory not found" in missing.output

    _make_skill(work, "project-demo", "qa")
    project = runner.invoke(cli, ["search", "demo"])
    assert "1. project-demo" in _strip_ansi(project.output)
    assert "bundled-demo" not in project.output


class TestCommandSearch:
    def test_search_found(self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
        _make_skill(tmp_path, "my-tester", "qa")
        monkeypatch.chdir(tmp_path)
        result = CliRunner().invoke(cli, ["search", "tester"])
        assert result.exit_code == 0
        assert "my-tester" in result.output

    def test_search_not_found(self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
        monkeypatch.chdir(tmp_path)
        result = CliRunner().invoke(cli, ["search", "zzznotfound"])
        assert result.exit_code == 0
        assert "No skills found" in result.output

    def test_search_with_dir(self, tmp_path: Path):
        _make_skill(tmp_path, "dir-tester", "qa")
        result = CliRunner().invoke(cli, ["search", "tester", "--dir", str(tmp_path / ".claude" / "skills")])
        assert result.exit_code == 0
        assert "dir-tester" in result.output

    def test_search_domain_filter(self, tmp_path: Path):
        _make_skill(tmp_path, "domain-hit", "qa")
        _make_skill(tmp_path, "domain-miss", "backend")
        result = CliRunner().invoke(
            cli, ["search", "domain", "--dir", str(tmp_path / ".claude" / "skills"), "--domain", "qa"]
        )
        assert result.exit_code == 0
        assert "domain-hit" in result.output
        assert "domain-miss" not in result.output

    def test_search_ranks_by_description_and_tags(self, tmp_path: Path):
        _make_skill(tmp_path, "desc-skill", "qa", description="contains unique-foo keyword")
        _make_skill(tmp_path, "tag-skill", "qa")
        result = CliRunner().invoke(cli, ["search", "unique-foo", "--dir", str(tmp_path / ".claude" / "skills")])
        assert result.exit_code == 0
        assert "desc-skill" in result.output

    def test_search_by_tag(self, tmp_path: Path):
        _make_skill(tmp_path, "tag-matched", "qa", tags="special-tag, x")
        _make_skill(tmp_path, "tag-other", "qa")
        result = CliRunner().invoke(cli, ["search", "special-tag", "--dir", str(tmp_path / ".claude" / "skills")])
        assert result.exit_code == 0
        assert "tag-matched" in result.output

    def test_search_empty_query_rejected(self, tmp_path: Path):
        _make_skill(tmp_path, "some-skill", "qa")
        result = CliRunner().invoke(cli, ["search", "   ", "--dir", str(tmp_path / ".claude" / "skills")])
        assert result.exit_code != 0
        assert "must not be empty" in _strip_ansi(result.output)

    def test_search_negative_limit_rejected(self, tmp_path: Path):
        _make_skill(tmp_path, "some-skill", "qa")
        result = CliRunner().invoke(
            cli, ["search", "skill", "--dir", str(tmp_path / ".claude" / "skills"), "--limit", "-5"]
        )
        assert result.exit_code != 0
        assert "--limit must be > 0" in _strip_ansi(result.output)


class TestCommandCatalog:
    def test_catalog_regenerates(self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
        _make_skill(tmp_path, "test-skill", "qa")
        monkeypatch.chdir(tmp_path)
        result = CliRunner().invoke(cli, ["catalog"])
        assert result.exit_code == 0
        catalog = json.loads((tmp_path / "skills_catalog.json").read_text(encoding="utf-8"))
        assert catalog["metadata"]["total_skills"] == 1

    def test_catalog_with_missing_skills(self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
        monkeypatch.chdir(tmp_path)
        result = CliRunner().invoke(cli, ["catalog"])
        assert result.exit_code != 0
        assert "No skills found" in result.output
        assert not (tmp_path / "skills_catalog.json").exists()

    def test_catalog_custom_dir_and_output(self, tmp_path: Path):
        _make_skill(tmp_path, "out-skill", "qa")
        out = tmp_path / "custom_catalog.json"
        result = CliRunner().invoke(
            cli, ["catalog", "--dir", str(tmp_path / ".claude" / "skills"), "--output", str(out)]
        )
        assert result.exit_code == 0
        catalog = json.loads(out.read_text(encoding="utf-8"))
        assert catalog["metadata"]["total_skills"] == 1
        assert catalog["skills"][0]["name"] == "out-skill"

    def test_catalog_reports_skipped_and_duplicates(self, tmp_path: Path):
        _make_skill(tmp_path, "same-name", "ai")
        _make_skill(tmp_path, "same-name", "qa")
        broken = tmp_path / ".claude" / "skills" / "qa" / "broken"
        broken.mkdir(parents=True)
        (broken / "SKILL.md").write_text("# No frontmatter here\n", encoding="utf-8")
        out = tmp_path / "catalog.json"
        result = CliRunner().invoke(
            cli, ["catalog", "--dir", str(tmp_path / ".claude" / "skills"), "--output", str(out)]
        )
        assert result.exit_code == 0
        output = _strip_ansi(result.output)
        assert "Skills: 1" in output
        assert "Skipped unparseable: qa/broken/SKILL.md" in output
        assert "Duplicate name (first kept): same-name (qa/same-name/SKILL.md)" in output


class TestCommandValidate:
    def test_validate_clean_skill(self, tmp_path: Path):
        _make_skill(tmp_path, "ok-skill", "qa")
        result = CliRunner().invoke(cli, ["validate", "--dir", str(tmp_path / ".claude" / "skills")])
        assert result.exit_code == 0
        output = _strip_ansi(result.output)
        assert "Total skills: 1" in output
        assert "Errors: 0" in output

    def test_validate_validates_ru_too(self, tmp_path: Path):
        skill_dir = _make_skill(tmp_path, "ru-skill", "qa")
        (skill_dir / "SKILL.ru.md").write_text(
            "---\nname: ru-skill\ndescription: desc-ru\ncategory: qa\n"
            "tags: [test]\nmodels: [sonnet]\nversion: 1.0.0\nlanguage: ru\n---\n# Skill\n"
            "## Быстрый старт\ncode\n## Валидация\nrun\n",
            encoding="utf-8",
        )
        result = CliRunner().invoke(cli, ["validate", "--dir", str(tmp_path / ".claude" / "skills")])
        assert result.exit_code == 0
        assert "Errors: 0" in _strip_ansi(result.output)

    def test_validate_json_report(self, tmp_path: Path):
        _make_skill(tmp_path, "json-skill", "qa")
        out = tmp_path / "validate.json"
        result = CliRunner().invoke(
            cli, ["validate", "--dir", str(tmp_path / ".claude" / "skills"), "--json", str(out)]
        )
        assert result.exit_code == 0
        data = json.loads(out.read_text(encoding="utf-8"))
        assert data["errors"] == 0
        assert data["total"] >= 1

    def test_validate_total_counts_en_skills_only(self, tmp_path: Path):
        _make_skill(tmp_path, "en-skill", "qa")
        orphan = tmp_path / ".claude" / "skills" / "qa" / "orphan-ru" / "SKILL.ru.md"
        orphan.parent.mkdir(parents=True)
        orphan.write_text(
            "---\nname: orphan-ru\ndescription: desc\ncategory: qa\n"
            "tags: [test]\nmodels: [sonnet]\nversion: 1.0\n---\n# Тест\n\nПросто перевод без английского оригинала.\n",
            encoding="utf-8",
        )
        result = CliRunner().invoke(cli, ["validate", "--dir", str(tmp_path / ".claude" / "skills")])
        assert result.exit_code == 0
        assert "Total skills: 1" in _strip_ansi(result.output)


class TestCommandStats:
    def test_stats(self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
        _make_skill(tmp_path, "stat-skill", "qa")
        monkeypatch.chdir(tmp_path)
        result = CliRunner().invoke(cli, ["stats"])
        assert result.exit_code == 0
        assert "Total skills: 1" in _strip_ansi(result.output)

    def test_stats_respects_dir(self, tmp_path: Path):
        _make_skill(tmp_path, "dir-skill", "qa")
        result = CliRunner().invoke(cli, ["stats", "--dir", str(tmp_path / ".claude" / "skills")])
        assert result.exit_code == 0
        assert "Total skills: 1" in _strip_ansi(result.output)

    def test_stats_json_report(self, tmp_path: Path):
        _make_skill(tmp_path, "json-skill", "qa")
        out = tmp_path / "stats.json"
        result = CliRunner().invoke(cli, ["stats", "--dir", str(tmp_path / ".claude" / "skills"), "--json", str(out)])
        assert result.exit_code == 0
        data = json.loads(out.read_text(encoding="utf-8"))
        assert data["total_skills"] == 1
        assert "domains" in data


class TestCommandStale:
    def _make_dated_skill(self, root: Path, name: str, updated: str) -> None:
        skill_dir = root / ".claude" / "skills" / "qa" / name
        skill_dir.mkdir(parents=True)
        (skill_dir / "SKILL.md").write_text(
            "---\n"
            f"name: {name}\n"
            "description: A test skill\n"
            "category: qa\n"
            "tags: [testing]\n"
            "models: [sonnet]\n"
            "version: 1.0.0\n"
            f"created: 2026-01-01\n"
            f"updated: {updated}\n"
            "---\n# Skill\n\n## Quick Start\ncode\n\n## Validation\ntests\n",
            encoding="utf-8",
        )

    def test_stale_flags_old_skill(self, tmp_path: Path):
        import datetime

        old = (datetime.datetime.now(tz=datetime.timezone.utc).date() - datetime.timedelta(days=200)).isoformat()
        self._make_dated_skill(tmp_path, "old-skill", old)
        result = CliRunner().invoke(cli, ["stale", "--dir", str(tmp_path / ".claude" / "skills")])
        assert result.exit_code == 0
        assert "old-skill" in _strip_ansi(result.output)

    def test_stale_clean_when_fresh(self, tmp_path: Path):
        import datetime

        today = datetime.datetime.now(tz=datetime.timezone.utc).date().isoformat()
        self._make_dated_skill(tmp_path, "fresh-skill", today)
        result = CliRunner().invoke(cli, ["stale", "--dir", str(tmp_path / ".claude" / "skills")])
        assert result.exit_code == 0
        assert "Nothing stale" in _strip_ansi(result.output)

    def test_stale_lists_undated(self, tmp_path: Path):
        _make_skill(tmp_path, "nodate-skill", "qa")
        result = CliRunner().invoke(cli, ["stale", "--dir", str(tmp_path / ".claude" / "skills")])
        assert result.exit_code == 0
        assert "nodate-skill" in _strip_ansi(result.output)

    def test_stale_accepts_zulu_timestamp(self, tmp_path: Path):
        self._make_dated_skill(tmp_path, "zulu-skill", "2026-09-28T00:00:00Z")
        result = CliRunner().invoke(cli, ["stale", "--dir", str(tmp_path / ".claude" / "skills"), "--days", "30"])
        assert result.exit_code == 0
        output = _strip_ansi(result.output)
        assert "zulu-skill" in output
        assert "unknown date" not in output

    def test_stale_compares_offset_timestamps_on_the_same_utc_day(self, tmp_path: Path):
        import datetime

        today = datetime.datetime.now(tz=datetime.timezone.utc).date()
        cutoff = today - datetime.timedelta(days=30)
        previous = cutoff - datetime.timedelta(days=1)
        # Each pair represents exactly the same instant, on opposite sides
        # of the strict age threshold in its respective local calendar.
        for name, date in {
            "old-utc": f"{previous}T23:30:00Z",
            "old-east": f"{cutoff}T01:30:00+02:00",
            "fresh-utc": f"{cutoff}T00:30:00Z",
            "fresh-west": f"{previous}T22:30:00-02:00",
        }.items():
            self._make_dated_skill(tmp_path, name, date)
        result = CliRunner().invoke(cli, ["stale", "--dir", str(tmp_path / ".claude/skills"), "--days", "30"])
        assert result.exit_code == 0
        output = _strip_ansi(result.output)
        assert "old-utc" in output and "old-east" in output
        assert "fresh-utc" not in output and "fresh-west" not in output

    def test_stale_marks_implausibly_future_dates(self, tmp_path: Path):
        import datetime

        today = datetime.datetime.now(tz=datetime.timezone.utc).date()
        self._make_dated_skill(tmp_path, "year-typo", (today + datetime.timedelta(days=366)).isoformat())
        self._make_dated_skill(tmp_path, "clock-skew", (today + datetime.timedelta(days=1)).isoformat())
        result = CliRunner().invoke(cli, ["stale", "--dir", str(tmp_path / ".claude/skills")])
        assert result.exit_code == 0
        output = _strip_ansi(result.output)
        assert "year-typo" in output and "[future date]" in output
        assert "clock-skew" not in output and "Nothing stale" not in output

    def test_stale_nonpositive_days_rejected(self, tmp_path: Path):
        _make_skill(tmp_path, "any-skill", "qa")
        result = CliRunner().invoke(cli, ["stale", "--dir", str(tmp_path / ".claude" / "skills"), "--days", "0"])
        assert result.exit_code != 0
        assert "--days must be > 0" in _strip_ansi(result.output)

    def test_stale_handles_malformed_date(self, tmp_path: Path):
        self._make_dated_skill(tmp_path, "baddate-skill", "not-a-date")
        result = CliRunner().invoke(cli, ["stale", "--dir", str(tmp_path / ".claude" / "skills")])
        assert result.exit_code == 0
        assert "baddate-skill" in _strip_ansi(result.output)
        assert "unknown date" in _strip_ansi(result.output)


class TestCommandQuality:
    def test_quality_json_report(self, tmp_path: Path):
        _make_skill(tmp_path, "quality-skill", "qa")
        out = tmp_path / "quality.json"
        result = CliRunner().invoke(
            cli, ["quality", "--dir", str(tmp_path / ".claude" / "skills"), "--json", str(out)]
        )
        assert result.exit_code == 0
        data = json.loads(out.read_text(encoding="utf-8"))
        assert data["total_skills"] == 1
        assert len(data["skills"]) == 1
        assert data["skills"][0]["name"] == "quality-skill"
        assert "score" in data["skills"][0]

    def test_quality_output_alias(self, tmp_path: Path):
        """--output works as an alias for --json."""
        _make_skill(tmp_path, "alias-skill", "qa")
        out = tmp_path / "quality_alias.json"
        result = CliRunner().invoke(
            cli, ["quality", "--dir", str(tmp_path / ".claude" / "skills"), "--output", str(out)]
        )
        assert result.exit_code == 0
        assert out.exists()
        data = json.loads(out.read_text(encoding="utf-8"))
        assert data["skills"][0]["name"] == "alias-skill"

    def test_quality_nonpositive_top_rejected(self, tmp_path: Path):
        _make_skill(tmp_path, "any-skill", "qa")
        result = CliRunner().invoke(cli, ["quality", "--dir", str(tmp_path / ".claude" / "skills"), "--top", "0"])
        assert result.exit_code != 0
        assert "--top must be > 0" in _strip_ansi(result.output)

    def test_quality_skips_broken_frontmatter(self, tmp_path: Path):
        broken = tmp_path / ".claude" / "skills" / "qa" / "broken"
        broken.mkdir(parents=True)
        (broken / "SKILL.md").write_text("---\nname: {unclosed\n---\n## Quick Start\nx\n", encoding="utf-8")
        result = CliRunner().invoke(cli, ["quality", "--dir", str(tmp_path / ".claude" / "skills")])
        assert result.exit_code == 0
        assert "Skills analyzed: 0" in _strip_ansi(result.output)

    def test_quality_skips_file_lost_mid_run(self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
        _make_skill(tmp_path, "ok-skill", "qa")
        _make_skill(tmp_path, "gone-skill", "qa")
        real_read_text = Path.read_text
        calls = {"n": 0}

        def flaky_read(self: Path, *args: Any, **kwargs: Any) -> str:
            if self.name == "SKILL.md" and "gone-skill" in str(self):
                calls["n"] += 1
                if calls["n"] > 1:  # scan saw it, quality re-read must not crash
                    raise OSError("file locked mid-run")
            return real_read_text(self, *args, **kwargs)

        monkeypatch.setattr(Path, "read_text", flaky_read)
        result = CliRunner().invoke(cli, ["quality", "--dir", str(tmp_path / ".claude" / "skills")])
        assert result.exit_code == 0
        output = _strip_ansi(result.output)
        assert "Skills analyzed: 1" in output
        assert "Skipped unreadable: gone-skill" in output


class TestCommandValidateErrors:
    def _write_broken_skill(self, root: Path, name: str) -> Path:
        skill_dir = root / ".claude" / "skills" / "qa" / name
        skill_dir.mkdir(parents=True)
        (skill_dir / "SKILL.md").write_text(
            "---\nname: wrong-name\ncategory: qa\n---\nshort\n", encoding="utf-8"
        )
        return skill_dir

    def test_validate_reports_errors(self, tmp_path: Path):
        self._write_broken_skill(tmp_path, "broken-skill")
        result = CliRunner().invoke(cli, ["validate", "--dir", str(tmp_path / ".claude" / "skills")])
        assert result.exit_code == 1
        output = _strip_ansi(result.output)
        assert "Errors: 1" in output

    def test_validate_empty_directory_is_not_success(self, tmp_path: Path) -> None:
        report = tmp_path / "report.json"
        args = ["validate", "--dir", str(tmp_path), "--json", str(report)]
        result = CliRunner().invoke(cli, args)
        assert result.exit_code == 1
        assert "No SKILL.md files found" in result.output
        assert '"total": 0' in report.read_text(encoding="utf-8")
        assert CliRunner().invoke(cli, [*args, "--report-only"]).exit_code == 0

    def test_validate_missing_dir_errors(self, tmp_path: Path):
        result = CliRunner().invoke(cli, ["validate", "--dir", str(tmp_path / "nope")])
        assert result.exit_code != 0
        assert "not found" in _strip_ansi(result.output)


class TestCommandInstall:
    def test_install_single_skill(self, tmp_path: Path):
        _make_skill(tmp_path, "install-me", "qa")
        target = tmp_path / "target" / ".claude" / "skills"
        result = CliRunner().invoke(
            cli, ["install", "install-me", "--target", str(target), "--dir", str(tmp_path / ".claude" / "skills")]
        )
        assert result.exit_code == 0
        assert (target / "qa" / "install-me" / "SKILL.md").exists()

    def test_install_missing_skill(self, tmp_path: Path):
        _make_skill(tmp_path, "other", "qa")
        result = CliRunner().invoke(
            cli, ["install", "ghost", "--target", str(tmp_path / "target"), "--dir", str(tmp_path / ".claude" / "skills")]
        )
        assert result.exit_code != 0
        assert "not found" in _strip_ansi(result.output)

    def test_install_duplicate_dirname_picks_sorted_first(self, tmp_path: Path):
        _make_skill(tmp_path, "dup", "qa", description="from qa")
        _make_skill(tmp_path, "dup", "ai", description="from ai")
        target = tmp_path / "target" / ".claude" / "skills"
        result = CliRunner().invoke(
            cli, ["install", "dup", "--target", str(target), "--dir", str(tmp_path / ".claude" / "skills")]
        )
        assert result.exit_code == 0
        installed = (target / "ai" / "dup" / "SKILL.md").read_text(encoding="utf-8")
        assert "from ai" in installed
        assert not (target / "qa").exists()

    def test_install_leaves_no_tmp_dir(self, tmp_path: Path):
        _make_skill(tmp_path, "clean-me", "qa")
        target = tmp_path / "target" / ".claude" / "skills"
        result = CliRunner().invoke(
            cli, ["install", "clean-me", "--target", str(target), "--dir", str(tmp_path / ".claude" / "skills")]
        )
        assert result.exit_code == 0
        assert not (target / "qa" / "clean-me.tmp").exists()

    def test_install_preserves_unowned_stale_tmp_dir(self, tmp_path: Path):
        _make_skill(tmp_path, "fresh-me", "qa")
        target = tmp_path / "target" / ".claude" / "skills"
        stale_tmp = target / "qa" / "fresh-me.tmp"
        stale_tmp.mkdir(parents=True)
        (stale_tmp / "leftover.txt").write_text("stale", encoding="utf-8")
        result = CliRunner().invoke(
            cli, ["install", "fresh-me", "--target", str(target), "--dir", str(tmp_path / ".claude" / "skills")]
        )
        assert result.exit_code == 0
        assert (stale_tmp / "leftover.txt").read_text(encoding="utf-8") == "stale"
        assert (target / "qa" / "fresh-me" / "SKILL.md").exists()

    def test_install_failure_cleans_tmp_and_raises(self, tmp_path: Path):
        _make_skill(tmp_path, "blocked-me", "qa")
        target = tmp_path / "target" / ".claude" / "skills"
        dest = target / "qa" / "blocked-me"
        dest.parent.mkdir(parents=True)
        dest.write_text("a file blocks the skill directory", encoding="utf-8")
        result = CliRunner().invoke(
            cli, ["install", "blocked-me", "--target", str(target), "--dir", str(tmp_path / ".claude" / "skills")]
        )
        assert result.exit_code != 0
        assert not (target / "qa" / "blocked-me.tmp").exists()

    def test_install_overwrites_existing(self, tmp_path: Path):
        _make_skill(tmp_path, "dup", "qa")
        target = tmp_path / "target" / ".claude" / "skills"
        CliRunner().invoke(cli, ["install", "dup", "--target", str(target), "--dir", str(tmp_path / ".claude" / "skills")])
        # second install overwrites without error
        result = CliRunner().invoke(
            cli, ["install", "dup", "--target", str(target), "--dir", str(tmp_path / ".claude" / "skills")]
        )
        assert result.exit_code == 0
        assert "already exists" in _strip_ansi(result.output)

    def test_install_updates_packaged_files_but_keeps_user_files(self, tmp_path: Path):
        source = _make_skill(tmp_path, "keep-notes", "qa", description="new version")
        target = tmp_path / "target"
        dest = target / "qa" / "keep-notes"
        notes = dest / "notes"
        notes.mkdir(parents=True)
        (dest / "SKILL.md").write_text("old version", encoding="utf-8")
        (notes / "my-notes.md").write_bytes(b"private notes")
        (dest / ".local-preferences").write_bytes(b"keep these settings")
        source_notes = source / notes.name
        source_notes.mkdir()
        (source_notes / "reference.md").write_bytes(b"new documentation")

        result = CliRunner().invoke(cli, ["install", "keep-notes", "--target", str(target), "--dir", str(source.parents[1])])

        assert result.exit_code == 0, result.output
        assert "new version" in (dest / "SKILL.md").read_text(encoding="utf-8")
        assert (dest / "SKILL.ru.md").is_file()
        assert (notes / "my-notes.md").read_bytes() == b"private notes"
        assert (notes / "reference.md").read_bytes() == b"new documentation"
        assert (dest / ".local-preferences").read_bytes() == b"keep these settings"
        assert list(dest.parent.iterdir()) == [dest]

    @pytest.mark.parametrize("existing_is_directory", [True, False])
    def test_install_refuses_file_directory_conflicts_without_changing_previous(
        self, tmp_path: Path, existing_is_directory: bool,
    ):
        source = _make_skill(tmp_path, "conflict", "qa")
        target = tmp_path / "target"
        dest = target / "qa" / "conflict"
        dest.mkdir(parents=True)
        (dest / "SKILL.md").write_text("old version", encoding="utf-8")
        as_directory, as_file = (dest, source) if existing_is_directory else (source, dest)
        (as_directory / "notes").mkdir()
        (as_directory / "notes" / "saved.txt").write_bytes(b"don't change")
        (as_file / "notes").write_bytes(b"don't overwrite")

        result = CliRunner().invoke(cli, ["install", "conflict", "--target", str(target), "--dir", str(source.parents[1])])

        assert result.exit_code != 0
        assert "File and directory collide" in _strip_ansi(result.output)
        assert (dest / "SKILL.md").read_text(encoding="utf-8") == "old version"
        assert (as_directory / "notes" / "saved.txt").read_bytes() == b"don't change"
        assert (as_file / "notes").read_bytes() == b"don't overwrite"
        assert list(dest.parent.iterdir()) == [dest]

    @pytest.mark.parametrize("link_in_existing", [True, False])
    def test_install_rejects_symbolic_links_without_changing_old_skill(self, tmp_path: Path, link_in_existing: bool):
        source = _make_skill(tmp_path, "real", "qa")
        target = tmp_path / "target"
        dest = target / "qa" / "real"
        dest.mkdir(parents=True)
        (dest / "SKILL.md").write_text("old version", encoding="utf-8")
        original = tmp_path / "plain.txt"
        original.write_bytes(b"not part of a skill")
        link = (dest if link_in_existing else source) / "link.txt"
        try:
            link.symlink_to(original)
        except (OSError, NotImplementedError):
            pytest.skip("Needs filesystem symlink support")

        result = CliRunner().invoke(cli, ["install", "real", "--target", str(target), "--dir", str(source.parents[1])])

        assert result.exit_code != 0
        assert "symbolic link" in _strip_ansi(result.output)
        assert link.is_symlink()
        assert original.read_bytes() == b"not part of a skill"
        assert (dest / "SKILL.md").read_text(encoding="utf-8") == "old version"
        assert list(dest.parent.iterdir()) == [dest]

    def test_install_restores_previous_skill_on_failed_swap(self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
        source = _make_skill(tmp_path, "try-again", "qa", description="new")
        target = tmp_path / "target"
        dest = target / "qa" / "try-again"
        dest.mkdir(parents=True)
        (dest / "SKILL.md").write_text("old version", encoding="utf-8")
        original_rename = Path.rename

        def fail_publish(path: Path, new: Path) -> Path:
            if path.name == "new":
                assert (path.parent / "previous" / "SKILL.md").read_text(encoding="utf-8") == "old version"
                raise PermissionError("fixture: rename denied")
            return original_rename(path, new)

        monkeypatch.setattr(Path, "rename", fail_publish)
        result = CliRunner().invoke(cli, ["install", "try-again", "--target", str(target), "--dir", str(source.parents[1])])
        assert result.exit_code != 0
        assert "rename denied" in _strip_ansi(result.output)
        assert (dest / "SKILL.md").read_text(encoding="utf-8") == "old version"
        assert list(dest.parent.iterdir()) == [dest]

    def test_install_keeps_previous_version_if_restore_fails(self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
        source = _make_skill(tmp_path, "recover-me", "qa")
        target = tmp_path / "target"
        dest = target / "qa" / "recover-me"
        dest.mkdir(parents=True)
        (dest / "SKILL.md").write_text("keep this", encoding="utf-8")
        original_rename = Path.rename

        def fail_swap(path: Path, new: Path) -> Path:
            if path.name in {"new", "previous"}:
                raise PermissionError("fixture: rename denied")
            return original_rename(path, new)

        monkeypatch.setattr(Path, "rename", fail_swap)
        result = CliRunner().invoke(cli, ["install", "recover-me", "--target", str(target), "--dir", str(source.parents[1])])
        assert result.exit_code != 0
        previous = next(dest.parent.glob(".recover-me.install-*/previous"))
        assert str(previous) in _strip_ansi(result.output)
        assert (previous / "SKILL.md").read_text(encoding="utf-8") == "keep this"
        assert not (dest.parent / ".recover-me.install.lock").exists()

    def test_install_respects_other_installers_lock(self, tmp_path: Path):
        source = _make_skill(tmp_path, "active", "qa")
        target = tmp_path / "target"
        category = target / "qa"
        lock = category / ".active.install.lock"
        lock.mkdir(parents=True)
        (lock / "owner").write_text("other installer", encoding="utf-8")

        result = CliRunner().invoke(cli, ["install", "active", "--target", str(target), "--dir", str(source.parents[1])])
        assert result.exit_code != 0
        assert "Installation is busy" in _strip_ansi(result.output)
        assert (lock / "owner").read_text(encoding="utf-8") == "other installer"
        assert list(category.iterdir()) == [lock]

    def test_install_rejects_target_category_symlink(self, tmp_path: Path):
        source = _make_skill(tmp_path, "not-here", "qa")
        target = tmp_path / "target"
        target.mkdir()
        elsewhere = tmp_path / "separate"
        elsewhere.mkdir()
        try:
            (target / "qa").symlink_to(elsewhere, target_is_directory=True)
        except (OSError, NotImplementedError):
            pytest.skip("Needs directory symlink support")

        result = CliRunner().invoke(cli, ["install", "not-here", "--target", str(target), "--dir", str(source.parents[1])])
        assert result.exit_code != 0
        assert "symbolic link" in _strip_ansi(result.output)
        assert not list(elsewhere.iterdir())

    def test_install_does_not_overwrite_source_checkout(self, tmp_path: Path):
        source = _make_skill(tmp_path, "keep-source", "qa")
        skills = str(source.parents[1])
        result = CliRunner().invoke(cli, ["install", "keep-source", "--target", skills, "--dir", skills])
        assert result.exit_code != 0
        assert "overlap" in _strip_ansi(result.output)
        assert (source / "SKILL.md").exists()

    def test_install_defaults_to_home_claude(self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
        _make_skill(tmp_path, "default-home", "qa")
        fake_home = tmp_path / "fakehome"
        fake_home.mkdir()
        monkeypatch.setattr("pathlib.Path.home", lambda: fake_home)
        result = CliRunner().invoke(
            cli, ["install", "default-home", "--dir", str(tmp_path / ".claude" / "skills")]
        )
        assert result.exit_code == 0
        assert (fake_home / ".claude" / "skills" / "qa" / "default-home" / "SKILL.md").exists()

    def test_install_not_in_bundled_fails(self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
        _make_skill(tmp_path, "local-only", "qa")
        monkeypatch.chdir(tmp_path)
        result = CliRunner().invoke(cli, ["install", "local-only", "--target", str(tmp_path / "out")])
        # not in bundled library -> not found without --dir
        assert result.exit_code != 0
        assert "not found" in _strip_ansi(result.output)


def _registry_payload() -> dict[str, Any]:
    return {
        "metadata": {"schema_version": "3.0", "total_skills": 2},
        "skills": [
            {
                "name": "agent-development",
                "description": "Build reliable LLM agents and agentic workflows.",
                "category": "ai",
                "tags": ["agents", "llm"],
                "languages": ["en", "ru"],
                "path": ".claude/skills/ai/agent-development",
            },
            {
                "name": "redis-caching",
                "description": "Cache hot paths with Redis.",
                "category": "database",
                "tags": ["redis", "caching"],
                "languages": ["en"],
                "path": ".claude/skills/database/redis-caching",
            },
        ],
    }


def test_score_entry_matches_local_scoring() -> None:
    entry = _registry_payload()["skills"][0]
    # "agent" содержится в имени (50), описании через "agentic" (25) и теге "agents" (10)
    assert cli_mod.score_entry(entry, "agent") == 85
    # только в описании
    assert cli_mod.score_entry(entry, "reliable") == 25
    # "llm" в описании (25) и в теге "llm" (10)
    assert cli_mod.score_entry(entry, "llm") == 35
    assert cli_mod.score_entry(entry, "zzz-no-match") == 0


def test_search_remote_prints_registry_results(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(cli_mod, "fetch_remote_catalog", lambda: _registry_payload()["skills"])
    result = CliRunner().invoke(cli, ["search", "agent", "--remote"])
    assert result.exit_code == 0, result.output
    out = _strip_ansi(result.output)
    assert "source: https://ssrjkk.github.io/agent-skills/skills_catalog.json" in out
    assert "agent-development" in out
    assert ".claude/skills/ai/agent-development" in out


def test_search_remote_respects_domain_and_limit(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(cli_mod, "fetch_remote_catalog", lambda: _registry_payload()["skills"])
    result = CliRunner().invoke(cli, ["search", "cache", "--remote", "--domain", "database"])
    assert result.exit_code == 0, result.output
    out = _strip_ansi(result.output)
    assert "redis-caching" in out
    assert "agent-development" not in out


def test_fetch_remote_catalog_raises_on_bad_payload(monkeypatch: pytest.MonkeyPatch) -> None:
    class FakeUrlopen:
        def __init__(self, payload: bytes) -> None:
            self._payload = payload

        def __enter__(self) -> FakeUrlopen:
            return self

        def __exit__(self, *args: object) -> None:
            return None

        def read(self, size: int) -> bytes:
            return self._payload[:size]

    monkeypatch.setattr(
        "claude_skills.registry._open_registry", lambda _req, **_kwargs: FakeUrlopen(b'{"unexpected": true}')
    )
    with pytest.raises(click.ClickException, match="unexpected registry payload"):
        cli_mod.fetch_remote_catalog()


def test_fetch_remote_catalog_raises_on_network_error(monkeypatch: pytest.MonkeyPatch) -> None:
    import urllib.error

    def boom(_req: object, **_kwargs: object) -> None:
        raise urllib.error.URLError("connection refused")

    monkeypatch.setattr("claude_skills.registry._open_registry", boom)
    with pytest.raises(click.ClickException, match="registry unavailable"):
        cli_mod.fetch_remote_catalog()



class TestConveyorsCommand:
    """agent-skills conveyors: print product pipelines with gates."""

    def _conveyor(self, root: Path) -> None:
        cdir = root / "conveyors"
        cdir.mkdir(parents=True)
        (cdir / "demo.json").write_text(json.dumps({
            "slug": "demo", "name": "Demo line", "icon": "*", "target": "svc",
            "tagline": "demo conveyor", "status": "live",
            "stages": [{
                "id": "mvp", "title": "Stage MVP", "goal": "ship it",
                "gates": ["ci green", "auth", "public url"],
                "skills": [], "prompts": [], "artifacts": ["url"]
            }]
        }), encoding="utf-8")

    def test_lists_stage_gates(self, tmp_path: Path):
        self._conveyor(tmp_path)
        result = CliRunner().invoke(cli, ["conveyors", "--dir", str(tmp_path), "--stage", "mvp"])
        assert result.exit_code == 0
        assert "Demo line" in result.output
        assert "[ ] ci green" in result.output

    def test_json_output(self, tmp_path: Path):
        self._conveyor(tmp_path)
        result = CliRunner().invoke(cli, ["conveyors", "--dir", str(tmp_path), "--json"])
        assert result.exit_code == 0
        payload = json.loads(result.output)
        assert payload[0]["slug"] == "demo"

    def test_missing_dir_fails(self, tmp_path: Path):
        result = CliRunner().invoke(cli, ["conveyors", "--dir", str(tmp_path)])
        assert result.exit_code == 1
        assert "no conveyors/" in result.output
