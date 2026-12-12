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
        assert (parser.form["data-report"] or "").count("## ") == 4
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
