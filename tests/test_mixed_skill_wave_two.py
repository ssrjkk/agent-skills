from __future__ import annotations

import json
import re
import runpy
from pathlib import Path
from typing import Any

import pytest

_SKILLS = Path(__file__).resolve().parents[1] / ".claude" / "skills"
_WAVE = (
    "gamedev/game-physics",
    "gamedev/unity-ecs",
    "communications/humanize-copy-pro",
    "communications/no-slop-writing",
    "embedded/rust-embedded",
    "blockchain/zk-proofs",
)


@pytest.mark.parametrize("skill", _WAVE)
def test_mixed_skill_examples_are_linked_in_both_languages(skill: str) -> None:
    folder = _SKILLS / skill
    paths: list[set[str]] = []
    for filename in ("SKILL.md", "SKILL.ru.md"):
        text = (folder / filename).read_text(encoding="utf-8")
        referenced = set(re.findall(r"\]\(\./(examples/[^)]+)\)", text))
        assert referenced and all((folder / name).is_file() for name in referenced)
        paths.append(referenced)
    assert paths[0] == paths[1]


def test_physics_fixture_bounces_settles_and_rejects_a_stall() -> None:
    recipe = _SKILLS / "gamedev/game-physics/examples/fixed_step.py"
    example = runpy.run_path(str(recipe))
    example["main"]()
    token = example["Token"](height=0.001, speed=-1)
    token.advance_ns(1_000_000)
    assert token.height == 0.001 and token.speed == -1
    token.advance_ns(8_000_000)
    assert token.height == 0
    assert 0 < token.speed < 1
    with pytest.raises(ValueError):
        token.advance_ns(250_000_001)


def test_releases_keep_fixture_facts_in_both_languages() -> None:
    file = _SKILLS / "communications/humanize-copy-pro/examples/release-note.json"
    data: dict[str, Any] = json.loads(file.read_text(encoding="utf-8"))
    assert set(data["facts"]) == {"change", "limitation", "action"}
    for lang in ("en", "ru"):
        version = data[lang]
        assert len(version["preserved"]) == 3
        assert all(fact in version["after"] for fact in version["preserved"])
        assert version["before"] != version["after"]


def test_claim_ledger_never_calls_target_a_measurement() -> None:
    file = _SKILLS / "communications/no-slop-writing/examples/review-ledger.json"
    ledger: dict[str, Any] = json.loads(file.read_text(encoding="utf-8"))
    observed, target, unknown = ledger["records"]
    assert [entry["status"] for entry in ledger["records"]] == ["observed", "target", "unknown"]
    assert "fixture" in observed["en"] and "фикстур" in observed["ru"]
    assert "not yet measured" in target["evidence"]
    assert target["en"].startswith("Target:") and target["ru"].startswith("Цель:")
    assert unknown["evidence"] is None
