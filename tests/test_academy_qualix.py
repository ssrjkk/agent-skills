"""Exercise the delivered ZIP, not the scripts in the working tree."""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path
from zipfile import ZipFile

import pytest

ROOT = Path(__file__).resolve().parents[1]
FOLDER = "qualix-contract"


@pytest.fixture
def lab(tmp_path: Path) -> Path:
    source = ROOT / "labs" / FOLDER
    with ZipFile(ROOT / "docs/academy/qualix-contract-v1.zip") as archive:
        names = archive.namelist()
        assert len(names) == 8
        assert set(names) == {f"{FOLDER}/{p.name}" for p in source.iterdir() if p.is_file()}
        for name in names:
            data = archive.read(name)
            assert data == (source / Path(name).name).read_bytes()
            (tmp_path / Path(name).name).write_bytes(data)
    return tmp_path


def run(lab: Path, *args: str, entry: str = "run_lab.py") -> subprocess.CompletedProcess[str]:
    return subprocess.run([sys.executable, "-I", "-B", entry, *args], cwd=lab, capture_output=True,
                          text=True, check=False, timeout=10)


def test_learning_loop(lab: Path) -> None:
    failed = run(lab, "--response", "response-regression.json", "--evidence", "regression.json")
    assert failed.returncode == 1, failed.stderr
    report = json.loads((lab / "regression.json").read_text("utf-8"))
    assert report["errors"] == [
        "$.items[0].username: required", "$.items[0].is_active: expected boolean",
        "$.total: expected integer",
    ]
    assert report["source_commit"] == "4b095ef1109e707256c86a305596e746330f2725"
    assert report["operation"] == "GET /api/v1/users"
    assert "example.invalid" not in failed.stdout
    accepted = run(lab, "--response", "response-correct.json", "--evidence", "corrected.json")
    assert accepted.returncode == 0, accepted.stderr
    assert json.loads(accepted.stdout)["valid"] is True
    overwrite = run(lab, "--response", "response-correct.json", "--evidence", "regression.json")
    assert overwrite.returncode == 2
    assert json.loads((lab / "regression.json").read_text("utf-8")) == report


@pytest.mark.parametrize(("value", "path"), [
    ([], "$: expected object"),
    ({"items": {}, "total": 0, "limit": 10, "offset": 0}, "$.items: expected array"),
    ({"items": [], "total": True, "limit": 10, "offset": 0}, "$.total: expected integer"),
    ({"items": [None], "total": 1, "limit": 10, "offset": 0}, "$.items[0]: expected object"),
])
def test_wrong_json_types(lab: Path, value: object, path: str) -> None:
    (lab / "input.json").write_text(json.dumps(value), "utf-8")
    result = run(lab, "--response", "input.json")
    assert result.returncode == 1
    assert json.loads(result.stdout)["errors"] == [path]


def test_invalid_input_and_changed_upstream(lab: Path) -> None:
    for raw in ("{", '{"total": NaN}'):
        (lab / "input.json").write_text(raw, "utf-8")
        assert run(lab, "--response", "input.json", "--evidence", "should-not-exist.json").returncode == 2
        assert not (lab / "should-not-exist.json").exists()
    changed = run(lab, "response-correct.json", entry="extract_schema.py")
    assert changed.returncode != 0
    assert "pinned byte digest" in changed.stderr
