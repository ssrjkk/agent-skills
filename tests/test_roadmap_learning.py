"""Exercise the reading/practice contract and every generated roadmap page."""
from __future__ import annotations

import json
from html.parser import HTMLParser
from pathlib import Path
from typing import Any

import pytest
from jsonschema import Draft7Validator  # type: ignore[import-untyped]

from tests.load_scripts import load_script

ROOT = Path(__file__).resolve().parents[1]
validate = load_script("validate_roadmaps.py")
site = load_script("build_docs.py")


def _learning() -> dict[str, Any]:
    return {
        "source": {"title": "Protocol & rules", "url": "https://standards.example.org/reference?one=1&two=2", "language": "en"},
        "guide": {"title": "Учебное упражнение", "url": "https://docs.example.org/ru/tutorial", "language": "ru"},
        "task": {"en": "Save the baseline record.", "ru": "Сохраните исходную запись."},
        "acceptance": {"en": "The saved record contains one ID.", "ru": "В сохранённой записи ровно один ID."},
    }


@pytest.mark.parametrize("value", [
    "http://official.example.com/guide", "/relative", "https://",
    "https://person:secret@docs.example.com/guide", "https://docs.example.com:8080/guide",
    "https://docs.example.com:invalid/guide", "https://127.0.0.1/guide", "https://portal.internal/guide",
    "https://docs.example.com /guide", "https://docs.example.com\\path", "https://[bad]/guide", None,
])
def test_public_https_link_is_required(value):
    reading = _learning()
    reading["source"]["url"] = value
    errors: list[str] = []
    validate._check_learning(Path("test.json"), ".stages[0]", reading, errors)
    assert len(errors) == 1 and "public HTTPS" in errors[0]


@pytest.mark.parametrize("edit, phrase", [
    (lambda x: x.pop("task"), "needs source, guide, task and acceptance"),
    (lambda x: x["guide"].update(url=x["source"]["url"]), "different reading material"),
    (lambda x: x["source"].update(language=""), "en/ru language"),
    (lambda x: x["task"].update(ru=""), "non-empty EN and RU"),
    (lambda x: x["task"].update(ru=x["task"]["en"]), "rather than copied verbatim"),
    (lambda x: x.update(acceptance=x["task"]), "beyond repeating the task"),
])
def test_content_contract_rejects_incomplete_or_duplicate_fields(edit, phrase):
    value = _learning()
    edit(value)
    errors: list[str] = []
    validate._check_learning(Path("test.json"), ".stages[0]", value, errors)
    assert any(phrase in error for error in errors)


class ReadingParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.links: list[tuple[str, str]] = []
        self.anchors: list[str] = []
        self.sections = 0

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        values = dict(attrs)
        if tag == "section" and values.get("class") == "rm-learning":
            self.sections += 1
        if tag == "div" and values.get("class") == "rm-stage":
            self.anchors.append(values.get("id") or "")
        language, url = values.get("hreflang"), values.get("href")
        if tag == "a" and language and url:
            self.links.append((url, language))


def test_stage_rendering_escapes_and_keeps_explicit_resource_language():
    value = _learning()
    value["source"]["title"] = '<strong>"raw" & label</strong>'
    stage = {"title": "Stage", "status": "live", "items": ["item"], "learning": value}
    assert "rm-learning" not in site.rm_stage_html(stage)
    rendered = site.rm_stage_html(stage, stage_number=3)
    assert '<strong>"raw"' not in rendered and "&lt;strong&gt;" in rendered
    parser = ReadingParser()
    parser.feed(rendered)
    assert parser.anchors == ["stage-3"]
    assert parser.sections == 1
    assert parser.links == [(d["url"], d["language"]) for d in (value["source"], value["guide"])]


def test_every_live_stage_is_present_in_json_and_html():
    schema = Draft7Validator(json.loads((ROOT / "roadmaps.schema.json").read_text(encoding="utf-8")))
    published = json.loads((ROOT / "docs/roadmaps.json").read_text(encoding="utf-8"))["tracks"]
    assert validate.validate_directory(ROOT / "roadmaps", require_learning=True) == []
    assert len(published) == 20
    for track in published:
        slug = track["slug"]
        authored = json.loads((ROOT / f"roadmaps/{slug}.json").read_text(encoding="utf-8"))
        schema.validate(authored)
        assert track == authored
        parser = ReadingParser()
        parser.feed((ROOT / f"docs/roadmaps/{slug}.html").read_text(encoding="utf-8"))
        assert parser.anchors == [f"stage-{i}" for i in range(1, len(track["stages"]) + 1)]
        assert parser.sections == len(track["stages"])
        assert parser.links == [(stage["learning"][kind]["url"], stage["learning"][kind]["language"])
                                for stage in track["stages"] for kind in ("source", "guide")]


def test_published_projects_carry_the_next_action_and_a_saved_artifact() -> None:
    overview = (ROOT / "docs/roadmaps.html").read_text(encoding="utf-8")
    library = (ROOT / "docs/academy/library.ru.html").read_text(encoding="utf-8")
    assert "var RM_DATA" not in overview
    assert 'class="journey-level journey-extensions"' in overview
    tracks = json.loads((ROOT / "docs/roadmaps.json").read_text(encoding="utf-8"))["tracks"]
    for level in ("start", "build", "advance"):
        assert f'id="level-{level}"' in overview
        assert f'data-route-level="{level}"' in library
    count = 0
    for track in tracks:
        journey = track["journey"]
        assert {"en", "ru"} == set(journey["first"])
        slug = track["slug"]
        page = (ROOT / f"docs/roadmaps/{slug}.html").read_text(encoding="utf-8")
        assert f'data-journey-route="{slug}"' in page
        assert f'id="{slug}" class="journey-card"' in overview
        assert 'data-journey-continue href="#stage-1"' in page
        assert page.count('class="journey-steps"') == len(track["stages"])
        assert page.count('class="journey-reading"') == len(track["stages"])
        assert page.count('journey-mark" data-journey-mark=') == len(track["stages"])
        elective = [s["checkpoint"]["optional"] for s in track["stages"]]
        assert not elective[0] and elective == sorted(elective)
        for stage in track["stages"]:
            plan = stage["checkpoint"]
            assert len(plan["steps"]) in (2, 3)
            assert stage["learning"]["acceptance"] != plan["deliverable"]
            count += 1
    assert count == 87
    assert validate.validate_directory(ROOT / "roadmaps", require_journey=True, require_learning=True) == []
