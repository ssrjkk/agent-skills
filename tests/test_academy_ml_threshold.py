"""Verify the shipped capstone's validation/holdout boundary."""
from __future__ import annotations

import hashlib
import json
import runpy
import subprocess
import sys
from pathlib import Path
from zipfile import ZipFile

import pytest

ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture
def lab(tmp_path: Path) -> Path:
    names = {"README.md", "README.ru.md", "run_lab.py", "validation.csv", "holdout.csv"}
    with ZipFile(ROOT / "docs/academy/ml-threshold-v1.zip") as archive:
        assert set(archive.namelist()) == {f"ml-threshold/{part}" for part in names}
        for part in names:
            content = archive.read(f"ml-threshold/{part}")
            assert content == (ROOT / "labs/ml-threshold" / part).read_bytes()
            (tmp_path / part).write_bytes(content)
    return tmp_path


def run(lab: Path, *args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run([sys.executable, "-I", "run_lab.py", *args], cwd=lab, capture_output=True,
                          text=True, check=False, timeout=10)


def test_validation_does_not_open_holdout(lab: Path) -> None:
    (lab / "holdout.csv").unlink()
    candidate = run(lab)
    assert candidate.returncode == 0, candidate.stderr
    plan = json.loads(candidate.stdout)
    assert len(plan["validation"]) == 5
    best_unconstrained, chosen = plan["validation"][:2]
    assert best_unconstrained["cost"] < chosen["cost"]
    assert best_unconstrained["reviews"] > plan["max_reviews"] == chosen["reviews"]
    bad = run(lab, "--threshold", "40", "--evidence", "report.json")
    assert bad.returncode == 2 and "holdout was not opened" in bad.stderr
    assert not (lab / "report.json").exists()


def test_holdout_savings_do_not_override_capacity(lab: Path) -> None:
    result = run(lab, "--threshold", "50", "--evidence", "report.json")
    assert result.returncode == 0, result.stderr
    saved = (lab / "report.json").read_bytes()
    report = json.loads(saved)
    assert report["holdout_sha256"] == hashlib.sha256((lab / "holdout.csv").read_bytes()).hexdigest()
    assert report["validation_sha256"] == hashlib.sha256((lab / "validation.csv").read_bytes()).hexdigest()
    assert (report["holdout"]["cost"], report["baseline"]["cost"]) == (7, 9)
    assert report["holdout"]["reviews"] == 6 > report["review_budget"] == 5
    assert not report["holdout_budget_met"]
    assert report["recommendation"] == "review_required"
    assert run(lab, "--threshold", "50", "--evidence", "report.json").returncode == 2
    assert (lab / "report.json").read_bytes() == saved


@pytest.mark.parametrize(("old", "new", "reason"), [
    ("H01,94", "V01,94", "overlap"),
    ("H01,94", "H02,94", "duplicate"),
    ("H01,94", "H01,110", "between"),
])
def test_invalid_holdout_is_rejected(lab: Path, old: str, new: str, reason: str) -> None:
    holdout = lab / "holdout.csv"
    holdout.write_text(holdout.read_text("utf-8").replace(old, new), "utf-8")
    result = run(lab, "--threshold", "50", "--evidence", "report.json")
    assert result.returncode == 2 and reason in result.stderr
    assert not (lab / "report.json").exists()

def test_exact_threshold_flags_and_ties_respect_capacity(lab: Path) -> None:
    lesson = runpy.run_path(str(lab / "run_lab.py"))
    evaluate = lesson["evaluate"]
    choose = lesson["choose_threshold"]
    at_boundary = evaluate([("same", 50, 1), ("below", 49, 1)], 50)
    assert (at_boundary["true_positive"], at_boundary["false_negative"], at_boundary["reviews"]) == (1, 1, 1)
    assert choose([
        {"threshold": 40, "reviews": 6, "cost": 0},
        {"threshold": 50, "reviews": 5, "cost": 4},
        {"threshold": 70, "reviews": 3, "cost": 4},
    ]) == 70
    with pytest.raises(ValueError, match="fits the validation review budget"):
        choose([{"threshold": 50, "reviews": 6, "cost": 0}])
