"""Verify the three receipt cases, localization and generated site links."""

import json
from pathlib import Path

import pytest

from tests.load_scripts import load_script

ROOT = Path(__file__).resolve().parent.parent
SOURCE = ROOT / "academy/web3-receipts.json"


@pytest.mark.parametrize("case", ["schema", "count", "identity", "invalid-status", "null-mismatch",
                                 "no-failed-case", "missing-copy", "blank-copy"])
def test_receipt_fixture_rejects_invalid_data(tmp_path: Path, case: str) -> None:
    data = json.loads(SOURCE.read_text(encoding="utf-8"))
    if case == "schema":
        data["schema"] = True
    elif case == "count":
        data["rows"].pop()
    elif case == "identity":
        data["rows"][0]["id"] = "04"
    elif case == "invalid-status":
        data["rows"][1]["status"] = False
    elif case == "null-mismatch":
        data["rows"][0]["status"] = 1
    elif case == "no-failed-case":
        data["rows"][1]["status"] = 1
    elif case == "missing-copy":
        del data["ru"]["solution"]
    else:
        data["en"]["submit"] = ""
    (tmp_path / "academy").mkdir()
    (tmp_path / "academy" / SOURCE.name).write_text(json.dumps(data), encoding="utf-8")
    with pytest.raises(ValueError):
        load_script("academy_web3.py").read_fixture(tmp_path)


@pytest.mark.parametrize("tail", ["", ".ru"])
def test_web3_localized_activity_is_linked_and_self_contained(tmp_path: Path, tail: str) -> None:
    assert load_script("build_academy.py").build_academy(tmp_path, ROOT)
    base = tmp_path / "academy"
    route = f"web3-receipts{tail}.html"
    html = (base / route).read_text(encoding="utf-8")
    for order, outcome in enumerate(("unverified", "failed", "success"), 1):
        assert f'name="record-{order:02d}" data-outcome="{outcome}"' in html
    assert "<td>4201</td><td>0</td>" in html
    assert "<td>4202</td><td>1</td>" in html
    assert 'href="../roadmaps/blockchain.html"' in html
    assert f'href="{route}"' in (base / f"index{tail}.html").read_text(encoding="utf-8")
