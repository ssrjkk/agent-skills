"""Run the versioned save system: migration, round-trip, tamper detection and future-version refusal."""

from __future__ import annotations

import json
import re
import runpy
import subprocess
import sys
from pathlib import Path

import pytest

SKILL = Path(__file__).resolve().parents[1] / ".claude/skills/gamedev/save-systems"
FENCE = re.compile(r"(?m)^\x60\x60\x60(\w+)\n([\s\S]*?)^\x60\x60\x60$")


def _fences(edition: str) -> list[tuple[str, str]]:
    return FENCE.findall((SKILL / edition).read_text(encoding="utf-8"))


def _blocks() -> dict[str, str]:
    english = _fences("SKILL.md")
    texts = [source for language, source in english if language == "text"]
    return {
        "envelopes": texts[0],
        "python": next(source for language, source in english if language == "python"),
        "output": texts[1],
        "rules": texts[2],
    }


def test_both_editions_share_identical_code_blocks() -> None:
    english = _fences("SKILL.md")
    assert english == _fences("SKILL.ru.md")
    assert [language for language, _ in english] == ["text", "python", "text", "text"]


def test_demo_prints_the_documented_result(tmp_path: Path) -> None:
    script = tmp_path / "save_system.py"
    script.write_text(_blocks()["python"], encoding="utf-8")
    run = subprocess.run([sys.executable, str(script)], cwd=tmp_path, capture_output=True, text=True, timeout=30, check=False)
    assert run.returncode == 0 and run.stderr == ""
    assert run.stdout.strip() == _blocks()["output"].strip()
    assert run.stdout.strip().splitlines() == [
        "migrated: {'player': 'Ada', 'coins': 120, 'level': 3, 'checkpoint': 'start'}",
        "roundtrip: {'checkpoint': 'pier', 'coins': 150, 'level': 4, 'player': 'Ada'}",
        "tampered: save file checksum mismatch",
        "future: save version 99 is newer than this build (2)",
        "temp files left: 0",
    ]


def test_checksum_save_load_and_error_paths(tmp_path: Path) -> None:
    script = tmp_path / "save_system.py"
    script.write_text(_blocks()["python"], encoding="utf-8")
    module = runpy.run_path(str(script))
    checksum, save, load = module["checksum"], module["save"], module["load"]

    assert checksum({"a": 1, "b": [2, 3]}) == checksum({"b": [2, 3], "a": 1})
    assert checksum({"a": 1}) != checksum({"a": 2})

    folder = tmp_path / "saves"
    folder.mkdir()
    target = folder / "slot_a.json"
    payload = {"player": "Ada", "coins": 10, "level": 1, "checkpoint": "start"}
    save(target, payload)
    assert load(target) == payload
    assert list(folder.glob("*.tmp")) == []

    save(target, {"player": "Ada", "coins": 20, "level": 2, "checkpoint": "pier"})
    assert load(target)["coins"] == 20
    envelope = json.loads(target.read_text(encoding="utf-8"))
    assert envelope["version"] == 2 and envelope["checksum"] == checksum(envelope["payload"])

    # a payload that cannot be serialised fails before the previous file is touched
    with pytest.raises(TypeError):
        save(target, {"player": object()})
    assert load(target)["coins"] == 20 and list(folder.glob("*.tmp")) == []

    missing = folder / "missing.json"
    missing.write_text(json.dumps({"version": 2, "payload": payload}), encoding="utf-8")
    with pytest.raises(ValueError, match="missing envelope fields"):
        load(missing)
    truncated = folder / "truncated.json"
    truncated.write_text('{"version": 2, "checksum": "x"', encoding="utf-8")
    with pytest.raises(ValueError):
        load(truncated)
    unknown = folder / "unknown.json"
    unknown.write_text(json.dumps({"version": 0, "checksum": checksum(payload), "payload": payload}), encoding="utf-8")
    with pytest.raises(ValueError, match="no migration path from version 0"):
        load(unknown)


def test_rules_and_envelope_examples_cover_the_contract() -> None:
    rules, envelopes = _blocks()["rules"], _blocks()["envelopes"]
    for needle in ("version", "checksum", "payload", "os.replace", "fsync", "fixture", "newer build", "server-side"):
        assert needle in rules, needle
    assert '"version": 1' in envelopes and '"version": 2' in envelopes and "gold" in envelopes
