"""Test the extracted, entirely synthetic receipt exercise entrypoint."""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path
from zipfile import ZipFile

import pytest


@pytest.fixture
def package(tmp_path: Path) -> Path:
    root = Path(__file__).resolve().parents[1]
    source = root / "labs" / "web3-finality"
    dest = tmp_path / "extracted-exercise"
    dest.mkdir()
    names = ("README.md", "README.ru.md", "run_lab.py", "answers-template.json", "snapshots.json")
    with ZipFile(root / "docs" / "academy" / "web3-finality-v1.zip") as archive:
        assert set(archive.namelist()) == {f"web3-finality/{part}" for part in names}
        for name in names:
            data = archive.read(f"web3-finality/{name}")
            assert data == (source / name).read_bytes()
            (dest / name).write_bytes(data)
    return dest


def run_lab(package: Path, *args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, "-I", "-B", "run_lab.py", *args],
        cwd=package,
        text=True,
        capture_output=True,
        timeout=10,
        check=False,
    )


def answers() -> dict[str, dict[str, str | int | None]]:
    return {
        "first_seen": {"status": "observed", "depth": 1},
        "after_fork": {"status": "orphaned", "depth": 0},
        "seen_again": {"status": "observed", "depth": 2},
        "threshold_reached": {"status": "confirmed", "depth": 3},
        "foreign_chain": {"status": "wrong_chain", "depth": None},
    }


def test_extracted_snapshots_and_reconciliation_evidence(package: Path) -> None:
    view = run_lab(package)
    assert view.returncode == 0, view.stderr
    assert json.loads(view.stdout) == json.loads((package / "snapshots.json").read_text(encoding="utf-8"))
    assert json.loads((package / "answers-template.json").read_text(encoding="utf-8")).keys() == answers().keys()
    (package / "answers.json").write_text(json.dumps(answers()), encoding="utf-8")
    result = run_lab(package, "--answers", "answers.json", "--evidence", "evidence.json")
    assert result.returncode == 0, result.stderr
    report = json.loads(result.stdout)
    assert report["scope"] == "local_synthetic_exercise"
    assert report["fixture"] == "synthetic-receipt-v1"
    assert report["passed"] is True
    assert {check["id"]: check["submitted"] for check in report["checks"]} == answers()
    assert json.loads((package / "evidence.json").read_text(encoding="utf-8")) == report


def test_different_block_hash_and_chain_id_cannot_be_overruled_by_depth(package: Path) -> None:
    attempted = answers()
    attempted["after_fork"] = {"status": "confirmed", "depth": 3}
    attempted["foreign_chain"] = {"status": "confirmed", "depth": 3}
    (package / "answers.json").write_text(json.dumps(attempted), encoding="utf-8")
    result = run_lab(package, "--answers", "answers.json", "--evidence", "report.json")
    assert result.returncode == 1, result.stderr
    report = json.loads(result.stdout)
    assert report["passed"] is False
    assert {check["id"] for check in report["checks"] if not check["passed"]} == {"after_fork", "foreign_chain"}
    original = (package / "report.json").read_bytes()
    assert run_lab(package, "--answers", "answers.json", "--evidence", "report.json").returncode == 2
    assert (package / "report.json").read_bytes() == original


@pytest.mark.parametrize("bad", ("invalid-json", "invalid-depth", "missing-snapshot", "null-on-same-chain", "duplicate-key", "non-json-number"))
def test_invalid_answer_input_does_not_write_evidence(package: Path, bad: str) -> None:
    attempted = answers()
    if bad == "invalid-depth":
        attempted["first_seen"]["depth"] = True
    elif bad == "missing-snapshot":
        attempted.pop("seen_again")
    elif bad == "null-on-same-chain":
        attempted["first_seen"]["depth"] = None
    payload = json.dumps(attempted)
    if bad == "duplicate-key":
        good = json.dumps(attempted["first_seen"])
        payload = payload.replace(good, '{"status": "confirmed", "status": "observed", "depth": 1}', 1)
        assert payload != json.dumps(attempted)
    elif bad == "invalid-json":
        payload = "{"
    elif bad == "non-json-number":
        payload = payload.replace('"depth": 1', '"depth": NaN', 1)
    (package / "answers.json").write_text(payload, encoding="utf-8")
    result = run_lab(package, "--answers", "answers.json", "--evidence", "report.json")
    assert result.returncode == 2
    assert "Cannot run the local exercise" in result.stderr
    assert not (package / "report.json").exists()
    if bad == "duplicate-key":
        assert "Duplicate JSON key: status" in result.stderr
    elif bad == "non-json-number":
        assert "Not a JSON value: NaN" in result.stderr
