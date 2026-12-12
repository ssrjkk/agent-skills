"""Checks for the synthetic forecasting dataset and its localized output."""

import json
from pathlib import Path

import pytest

from tests.load_scripts import load_script

ROOT = Path(__file__).resolve().parent.parent


@pytest.mark.parametrize("rows", [[], [[10, 9, False]] * 3, [[10, -1, 11]] * 3, [[10, 11, 9]] * 3,
                                   [[10, 10, 10], [20, 20, 21], [30, 30, 30]]])
def test_ml_build_rejects_ambiguous_or_invalid_data(tmp_path: Path, rows: list[list[int]]) -> None:
    fixture = json.loads((ROOT / "academy/ml-eval.json").read_text(encoding="utf-8"))
    fixture["rows"] = rows
    (tmp_path / "academy").mkdir()
    (tmp_path / "academy/ml-eval.json").write_text(json.dumps(fixture), encoding="utf-8")
    with pytest.raises(ValueError):
        load_script("academy_ml.py").read_fixture(tmp_path)


@pytest.mark.parametrize("lang, tail", [("en", ""), ("ru", ".ru")])
def test_ml_evidence_matches_fixture_and_links(tmp_path: Path, lang: str, tail: str) -> None:
    assert load_script("build_academy.py").build_academy(tmp_path, ROOT)
    dest = tmp_path / "academy"
    html = (dest / f"ml-eval{tail}.html").read_text(encoding="utf-8")
    assert f'<html lang="{lang}"' in html
    assert 'data-a="1" data-b="3" data-winner="a"' in html
    assert "(1 + 2 + 0) ÷ 3 = 1" in html
    assert "(2 + 3 + 4) ÷ 3 = 3" in html
    assert 'href="../roadmaps/ai.html"' in html
    assert 'src="ml-eval.js"' in html
    assert f'href="ml-eval{tail}.html"' in (dest / f"index{tail}.html").read_text(encoding="utf-8")


@pytest.mark.parametrize(
    ("section", "key", "value", "message"),
    [(None, "schema", True, "schema"), (None, "id", "not-an-exercise", "schema"),
     ("ru", "method", "", "localization: ru"), ("en", "actual", [], "localization: en")],
)
def test_ml_build_rejects_wrong_schema_or_copy(
    tmp_path: Path, section: str | None, key: str, value: object, message: str,
) -> None:
    fixture = json.loads((ROOT / "academy/ml-eval.json").read_text(encoding="utf-8"))
    (fixture if section is None else fixture[section])[key] = value
    (tmp_path / "academy").mkdir()
    (tmp_path / "academy/ml-eval.json").write_text(json.dumps(fixture), encoding="utf-8")
    with pytest.raises(ValueError, match=message):
        load_script("academy_ml.py").read_fixture(tmp_path)
