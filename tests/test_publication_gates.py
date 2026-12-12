"""Publication guards should catch stale catalogs and malformed conveyor data."""
from __future__ import annotations

import json
import sys
from pathlib import Path

from tests.load_scripts import load_script

ROOT = Path(__file__).resolve().parent.parent


def test_npm_sync_rejects_missing_and_stale_then_updates(monkeypatch, tmp_path, capsys):
    mod = load_script("sync_npm.py")
    monkeypatch.setattr(mod, "ROOT", tmp_path)
    monkeypatch.setattr(sys, "argv", ["sync_npm", "--check"])
    assert mod.main() == 1
    (tmp_path / "pyproject.toml").write_text('version = "1.2.3"\n', encoding="utf-8")
    (tmp_path / "npm").mkdir()
    pkg = tmp_path / "npm" / "package.json"
    pkg.write_text('{"version":"1.1.1"}', encoding="utf-8")
    source = tmp_path / "skills_catalog.json"
    source.write_text('{"metadata":{"generated_at":"today"},"skills":[{"name":"margins","rank":3}]}', encoding="utf-8")
    assert mod.main() == 1
    snapshot = tmp_path / "npm" / "skills_catalog.json"
    snapshot.write_text('{"metadata":{"generated_at":"yesterday"},"skills":[{"name":"old","rank":"2"}]}', encoding="utf-8")
    assert mod.main() == 1
    assert "version" in capsys.readouterr().err
    monkeypatch.setattr(sys, "argv", ["sync_npm"])
    assert mod.main() == 0
    assert json.loads(pkg.read_text())["version"] == "1.2.3"
    assert snapshot.read_bytes() == source.read_bytes()
    monkeypatch.setattr(sys, "argv", ["sync_npm", "--check"])
    snapshot.write_text('{"metadata":{"generated_at":"yesterday"},"skills":[{"name":"old","rank":"2"}]}', encoding="utf-8")
    assert mod.main() == 1
    assert "skills[0].rank" in capsys.readouterr().err
    snapshot.write_text(source.read_text().replace("today", "yesterday"), encoding="utf-8")
    assert mod.main() == 0


def test_live_conveyors_valid_with_actual_catalog():
    mod = load_script("validate_conveyors.py")
    assert mod.validate_directory(ROOT / "conveyors", ROOT / "docs" / "skills_catalog.json") == []
    assert mod.main() == 0


def test_malformed_conveyor_reports_errors_instead_of_crashing(tmp_path):
    mod = load_script("validate_conveyors.py")
    assert "no conveyor files" in mod.validate_directory(tmp_path)[0]
    source = tmp_path / "case.json"
    source.write_text("{", encoding="utf-8")
    assert "unreadable JSON" in mod.validate_directory(tmp_path)[0]
    source.write_text("[]", encoding="utf-8")
    assert "JSON object" in mod.validate_directory(tmp_path)[0]
    source.write_text("{}", encoding="utf-8")
    assert "missing required key" in mod.validate_directory(tmp_path)[0]
    source.write_text(json.dumps({"slug": "", "name": "", "icon": 1, "tagline": "", "target": "",
                                 "status": [], "stages": {}}), encoding="utf-8")
    result = mod.validate_directory(tmp_path)
    assert any("status must" in e for e in result)
    assert any("non-empty array" in e for e in result)


def test_conveyor_en_ru_mirror_catalog_and_prompt_constraints(tmp_path):
    mod = load_script("validate_conveyors.py")
    track = json.loads((ROOT / "conveyors" / "ai-agent-to-production.json").read_text())
    track["stages"] = [dict(track["stages"][0]), "invalid stage"]
    stage = track["stages"][0]
    stage.update({"gates": None, "artifacts": [], "prompts": ["not a slug", "absent"], "skills": ["absent"]})
    del stage["artifacts_ru"]
    del stage["title_ru"]
    source = tmp_path / f"{track['slug']}.json"
    source.write_text(json.dumps(track), encoding="utf-8")
    cat = tmp_path / "registry.txt"
    cat.write_text('{"skills":[]}', encoding="utf-8")
    result = mod.validate_directory(tmp_path, cat, tmp_path)
    for expected in ("gates must", "artifacts_ru", "unknown skills", "prompt slug",
                     "prompt RU mirror", "stage must be an object", "title_ru"):
        assert any(expected in e for e in result)
    cat.write_text("[]", encoding="utf-8")
    assert "invalid catalog" in mod.validate_directory(tmp_path, cat, tmp_path)[0]
