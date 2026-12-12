"""Run the extracted event-reconciliation starter and a sample learner edit."""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path
from zipfile import ZipFile

import pytest

LEARNER_FILES = {"README.md", "README.ru.md", "fixtures.json", "checks.py", "reconcile.py", "run_lab.py"}


@pytest.fixture
def package(tmp_path: Path) -> Path:
    root = Path(__file__).resolve().parents[1]
    source = root / "labs" / "web3-reconciliation"
    dest = tmp_path / "extracted-exercise"
    dest.mkdir()
    with ZipFile(root / "docs/academy/web3-reconciliation-v1.zip") as archive:
        assert set(archive.namelist()) == {f"web3-reconciliation/{name}" for name in LEARNER_FILES}
        for name in LEARNER_FILES:
            data = archive.read(f"web3-reconciliation/{name}")
            assert data == (source / name).read_bytes()
            (dest / name).write_bytes(data)
    return dest


def run_lab(package: Path, name: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, "-E", "-s", "-B", "run_lab.py", "--evidence", name],
        cwd=package,
        text=True,
        capture_output=True,
        timeout=10,
        check=False,
    )


def test_extracted_starter_is_red_for_the_ledger_regressions(package: Path) -> None:
    starter = run_lab(package, "before.json")
    assert starter.returncode == 1, starter.stderr
    report = json.loads(starter.stdout)
    assert report["fixture"] == "training-event-ledger-v1"
    assert report["scope"] == "local_synthetic_exercise"
    assert report["passed"] is False
    assert json.loads((package / "before.json").read_text(encoding="utf-8")) == report
    assert {r["id"] for r in report["checks"] if r["status"] == "fail"} == {
        "test_canonical_tally",
        "test_conflicting_canonical_id_is_rejected",
        "test_repeat_and_order_do_not_change_tally",
    }


def test_learner_implementation_and_original_check_produce_green_evidence(package: Path) -> None:
    starter = package / "reconcile.py"
    prefix = starter.read_text(encoding="utf-8").split("def reconcile(", 1)[0]
    starter.write_text(prefix + """def reconcile(canonical, events):
    active = {}
    for event in events:
        if canonical.get(str(event["height"])) != event["block_hash"]:
            continue
        if event["id"] in active and event != active[event["id"]]:
            raise ValueError("conflicting canonical rows")
        active[event["id"]] = event
    balances = {}
    for event in active.values():
        key = event["account"]
        balances[key] = balances.get(key, 0) + event["delta"]
    return balances
""", encoding="utf-8")
    checks = package / "checks.py"
    with checks.open("a", encoding="utf-8") as handle:
        handle.write("""
def test_learner_id_reused_after_fork(fixtures):
    snapshot = deepcopy(fixtures["after_fork"])
    snapshot["events"][1]["id"] = "replacement"
    assert totals(snapshot) == {"demo-blue": 11, "demo-gold": 2}
""")
    result = run_lab(package, "after.json")
    assert result.returncode == 0, result.stderr
    report = json.loads(result.stdout)
    assert report["passed"] is True
    assert {"id": "test_learner_id_reused_after_fork", "status": "pass"} in report["checks"]
    saved = (package / "after.json").read_bytes()
    assert run_lab(package, "after.json").returncode == 2
    assert (package / "after.json").read_bytes() == saved
