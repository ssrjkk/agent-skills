"""Validate reproducibility and packaging for the synthetic ML practice."""

from __future__ import annotations

import json
import runpy
import subprocess
import sys
from pathlib import Path
from zipfile import ZipFile

import pytest


@pytest.fixture
def package(tmp_path: Path) -> Path:
    root = Path(__file__).resolve().parents[1]
    source = root / "labs" / "ml-evaluation"
    dest = tmp_path / "extracted-exercise"
    dest.mkdir()
    names = ("README.md", "README.ru.md", "run_lab.py")
    with ZipFile(root / "docs" / "academy" / "ml-evaluation-v1.zip") as archive:
        assert set(archive.namelist()) == {f"ml-evaluation/{part}" for part in names}
        for name in names:
            data = archive.read(f"ml-evaluation/{name}")
            assert data == (source / name).read_bytes()
            (dest / name).write_bytes(data)
    return dest


def run_lab(package: Path, seed: int, evidence: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, "-I", "-B", "run_lab.py", "--seed", str(seed), "--evidence", evidence],
        cwd=package,
        text=True,
        capture_output=True,
        timeout=10,
        check=False,
    )


def test_packaged_lab_reports_one_invalid_and_one_valid_score(package: Path) -> None:
    result = run_lab(package, 7, "evidence.json")
    assert result.returncode == 0, result.stderr
    report = json.loads(result.stdout)
    assert json.loads((package / "evidence.json").read_text()) == report
    assert (report["scope"], report["train_count"], report["test_count"]) == ("local_synthetic_exercise", 60, 20)
    leaked = report["leaked_demo"]
    valid = report["valid_demo"]
    assert leaked["available_at_dispatch"] is False
    assert leaked["metrics"]["accuracy"] == 1
    assert valid["available_at_dispatch"] is True
    assert valid["metrics"]["accuracy"] == 0.65
    assert report["majority_baseline"]["accuracy"] == 0.5
    assert sum(valid["metrics"][key] for key in (
        "true_positive", "false_positive", "true_negative", "false_negative"
    )) == report["test_count"]


def test_disjoint_test_set_reproducible_and_balanced(package: Path) -> None:
    lab = runpy.run_path(str(package / "run_lab.py"))
    rows = lab["make_data"]()
    train, test = lab["split"](rows, 7)
    train_ids, test_ids = {row.row_id for row in train}, {row.row_id for row in test}
    assert len(train_ids) == 60 and len(test_ids) == 20
    assert train_ids.isdisjoint(test_ids)
    assert train_ids | test_ids == {row.row_id for row in rows}
    assert sum(row.late for row in test) == 10
    assert lab["split"](rows, 7) == (train, test)
    assert {r.row_id for r in lab["split"](rows, 23)[1]} != test_ids


def test_repeated_run_changes_only_when_seed_changes_and_preserves_evidence(package: Path) -> None:
    first = run_lab(package, 7, "first.json")
    second = run_lab(package, 7, "second.json")
    other_seed = run_lab(package, 23, "other.json")
    assert first.returncode == second.returncode == other_seed.returncode == 0
    assert first.stdout == second.stdout
    assert json.loads(first.stdout)["test_ids_sha256"] != json.loads(other_seed.stdout)["test_ids_sha256"]
    assert run_lab(package, 23, "first.json").returncode == 2
    assert (package / "first.json").read_text() == first.stdout
