"""Exercise the public download from outside the repository."""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path
from zipfile import ZipFile

import pytest

PUBLIC_FILES = {
    "README.md",
    "README.ru.md",
    "contract_checks.py",
    "order_lifecycle.py",
    "run_lab.py",
}


@pytest.fixture
def package(tmp_path: Path) -> Path:
    root = Path(__file__).resolve().parents[1]
    source = root / "labs" / "qa-capstone"
    dest = tmp_path / "extracted-exercise"
    dest.mkdir()
    with ZipFile(root / "docs" / "academy" / "qa-capstone-v1.zip") as archive:
        assert set(archive.namelist()) == {f"qa-capstone/{name}" for name in PUBLIC_FILES}
        for name in PUBLIC_FILES:
            data = archive.read(f"qa-capstone/{name}")
            assert data == (source / name).read_bytes()
            (dest / name).write_bytes(data)
    return dest


def run(package: Path, fixture: str, evidence: Path) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, "-E", "-s", "-B", "run_lab.py", "--fixture", fixture, "--evidence", str(evidence)],
        cwd=package,
        text=True,
        capture_output=True,
        timeout=10,
        check=False,
    )


@pytest.mark.parametrize(("profile", "code", "cancel_status"), [
    ("regression", 1, "fail"),
    ("correct", 0, "pass"),
])
def test_packaged_red_green_evidence(package: Path, profile: str, code: int, cancel_status: str) -> None:
    evidence = package / "evidence.json"
    result = run(package, profile, evidence)
    assert result.returncode == code, result.stderr
    assert json.loads(evidence.read_text(encoding="utf-8")) == {
        "schema": 1,
        "lab": "qa-order-lifecycle",
        "version": 1,
        "fixture": profile,
        "scope": "local_synthetic_exercise",
        "passed": code == 0,
        "checks": [
            {"id": "test_paid_order_can_ship", "status": "pass"},
            {"id": "test_shipped_order_cannot_be_canceled", "status": cancel_status},
        ],
    }


def test_learner_check_is_run_and_exported_without_overwriting(package: Path) -> None:
    checks = package / "contract_checks.py"
    text = checks.read_text(encoding="utf-8")
    anchor = "    return unittest.defaultTestLoader"
    own_check = (
        "        def test_my_pending_order_cannot_ship(self) -> None:\n"
        "            order = Order()\n"
        "            self.assertEqual((apply_action(order, 'ship'), order.status), (False, 'pending'))\n\n"
    )
    checks.write_text(text.replace(anchor, own_check + anchor), encoding="utf-8")
    evidence = package / "evidence.json"
    result = run(package, "correct", evidence)
    assert result.returncode == 0, result.stderr
    previous = evidence.read_bytes()
    assert {"id": "test_my_pending_order_cannot_ship", "status": "pass"} in json.loads(previous)["checks"]
    assert run(package, "regression", evidence).returncode == 2
    assert evidence.read_bytes() == previous
