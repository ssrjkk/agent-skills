from __future__ import annotations

import json
from html.parser import HTMLParser
from pathlib import Path

import pytest

from tests.load_scripts import load_script

ROOT = Path(__file__).resolve().parents[1]


class Cases(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.inputs: list[dict[str, str | None]] = []
        self.form: dict[str, str | None] = {}

    def handle_starttag(self, tag, attrs):
        if tag == "input":
            self.inputs.append(dict(attrs))
        if tag == "form":
            self.form = dict(attrs)


def test_build_linked_bilingual_lab(tmp_path):
    module = load_script("build_academy.py")
    assert module.build_academy(tmp_path, ROOT)
    for locale, file in [("en", "qa.html"), ("ru", "qa.ru.html")]:
        content = (tmp_path / "academy" / file).read_text(encoding="utf-8")
        assert f'<html lang="{locale}" data-fixed-lang="{locale}">' in content
        assert "academy.js" in content and "../roadmaps/qa.html" in content
        parser = Cases()
        parser.feed(content)
        assert [v["value"] for v in parser.inputs if v["data-fails"] == "true"] == ["boundary"]
        assert parser.form["data-qa-case"] == "qa-checkout-01-v1"
        report = parser.form["data-report"] or ""
        assert report.count("## ") == 4
        assert "qa-checkout-01 v1" in report
        assert ("Учебная симуляция" if locale == "ru" else "Training simulation") in report
        assert ("таблицу" if locale == "ru" else "recorded checkout results") in report
        separator = " " if locale == "ru" else ","
        assert f"| 2{separator}999 ₽ | 299 ₽ | 299 ₽ |" in report
        assert f"| 3{separator}000 ₽ | 0 ₽ | 299 ₽ |" in report
        assert f"| 3{separator}001 ₽ | 0 ₽ | 0 ₽ |" in report
    assert not module.build_academy(tmp_path, tmp_path)


@pytest.mark.parametrize("defect", ["bad-fixture", "bad-locale"])
def test_rejects_inconsistent_course_data(tmp_path, defect):
    module = load_script("build_academy.py")
    path = tmp_path / "academy" / "qa.json"
    path.parent.mkdir()
    course = json.loads((ROOT / "academy" / "qa.json").read_text())
    if defect == "bad-fixture":
        course["fixture"][1]["actual_shipping"] = 0
    else:
        course["ru"]["columns"].pop()
    path.write_text(json.dumps(course))
    with pytest.raises(ValueError):
        module.read_course(tmp_path)


def test_api_regression_fixtures_are_tied_to_the_first_lesson(tmp_path):
    module = load_script("build_academy.py")
    assert module.build_academy(tmp_path, ROOT)
    base = tmp_path / "academy"
    observed, corrected = (json.loads((base / f"qa-api-{variant}.json").read_text())
                           for variant in ("observed", "corrected"))
    assert observed["case_id"] == corrected["case_id"] == "qa-checkout-01"
    assert [row["subtotal_rub"] for row in observed["cases"]] == [2999, 3000, 3001]
    expectation = [299, 0, 0]
    assert [row["shipping_rub"] == value for row, value in zip(observed["cases"], expectation, strict=True)] == [
        True, False, True
    ]
    assert [row["shipping_rub"] for row in corrected["cases"]] == expectation
    assert 'data-fixed-lang="ru"' in (base / "qa-api.ru.html").read_text()
    assert 'href="qa-api.html"' in (base / "qa.html").read_text()


def test_atlas_routes_keep_roadmaps_distinct_from_interactive_practice(tmp_path):
    module = load_script("build_academy.py")
    assert module.build_academy(tmp_path, ROOT)
    dest = tmp_path / "academy"
    html = (dest / "index.ru.html").read_text(encoding="utf-8")
    assert '<html lang="ru" data-fixed-lang="ru">' in html
    assert 'data-case-one="qa-checkout-01-v1"' in html
    assert 'data-case-two="qa-shipping-api-02-v1"' in html
    assert html.count("data-atlas-node=") == 4
    assert html.count("Интерактивный пилот") == 2
    assert html.count("Только роадмап") == 6
    assert 'href="../roadmaps/blockchain.html"' in html
    assert 'href="qa.ru.html" data-atlas-start' in html
    assert 'href="index.ru.html#atlas"' in (dest / "qa-api.ru.html").read_text(encoding="utf-8")


def test_atlas_rejects_an_unreviewed_route(tmp_path):
    atlas = load_script("academy_atlas.py")
    data = json.loads((ROOT / "academy" / "atlas.json").read_text(encoding="utf-8"))
    data["tracks"][0]["href"] = "https://example.org"
    root = tmp_path / "academy"
    root.mkdir()
    (root / "atlas.json").write_text(json.dumps(data), encoding="utf-8")
    with pytest.raises(ValueError, match="unsupported Academy track"):
        atlas.read_atlas(tmp_path)
