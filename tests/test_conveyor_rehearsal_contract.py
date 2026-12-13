from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
ORDER = {
    "ai-agent-to-production": (
        "agent-spec",
        "agent-prototype",
        "agent-mvp",
        "agent-hardening",
        "agent-production",
    ),
    "prototype-to-production": ("spec", "prototype", "mvp", "hardening", "production"),
}


@pytest.mark.parametrize("slug", sorted(ORDER))
def test_stage_ids_and_bilingual_prompt_refs_survive_rehearsal_edit(slug: str) -> None:
    path = ROOT / "conveyors" / f"{slug}.json"
    conveyor = json.loads(path.read_text(encoding="utf-8"))
    stages = conveyor["stages"]
    assert tuple(stage["id"] for stage in stages) == ORDER[slug]
    for i, stage in enumerate(stages, start=1):
        assert stage["title"].startswith(f"Stage {i} · ")
        assert stage["title_ru"].startswith(f"Этап {i} · ")
        assert len(stage["gates"]) == len(stage["gates_ru"]) == 4
        assert len(stage["artifacts"]) == len(stage["artifacts_ru"]) == 2
        for prompt in stage["prompts"]:
            for suffix in (".md", ".ru.md"):
                doc = ROOT / "prompts" / (prompt + suffix)
                assert "```text\n" in doc.read_text(encoding="utf-8")


def test_published_local_example_has_observable_checks(tmp_path: Path) -> None:
    file = ROOT / "examples" / "conveyor-checks" / "run.py"
    completed = subprocess.run(
        [sys.executable, str(file)],
        cwd=tmp_path,
        check=True,
        capture_output=True,
        text=True,
        timeout=10,
    )
    assert json.loads(completed.stdout) == {"passed": 9, "total": 9, "failed": []}
    assert not list(tmp_path.iterdir())


@pytest.mark.parametrize("slug", sorted(ORDER))
def test_public_stage_gates_are_readable_and_point_to_the_local_example(slug: str) -> None:
    html = (ROOT / "docs" / "conveyors" / f"{slug}.html").read_text(encoding="utf-8")
    assert "python3 examples/conveyor-checks/run.py" in html
    assert 'href="https://github.com/ssrjkk/agent-skills/blob/main/examples/conveyor-checks/run.py"' in html
    assert html.count(">What to check</span>") == 5
    assert html.count(">Что проверить</span>") == 5
    assert '<input type="checkbox" disabled>' not in html


def test_ledger_requires_the_current_prompts_and_executable_fixture() -> None:
    ledger = json.loads((ROOT / "academy" / "reviews.json").read_text(encoding="utf-8"))["reviews"]
    for slug in ORDER:
        data = json.loads((ROOT / "conveyors" / f"{slug}.json").read_text(encoding="utf-8"))
        prompts = {pr for stage in data["stages"] for pr in stage["prompts"]}
        expected = {f"conveyors/{slug}.json", "examples/conveyor-checks/run.py"}
        expected.update(f"prompts/{prompt}{variant}.md" for prompt in prompts for variant in ("", ".ru"))
        assert set(ledger[f"conveyor:{slug}"]["sha256"]) == expected
