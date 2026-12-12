from __future__ import annotations

import json
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "labs" / "qa-delivery"
PAGES = ROOT / "docs" / "academy"


def test_published_lab_files_match_source_and_both_pages_link_to_them() -> None:
    for filename in ("delivery.py", "check_delivery.py"):
        assert (PAGES / "qa-delivery-lab" / filename).read_bytes() == (SOURCE / filename).read_bytes()
        for page in ("qa-lab.html", "qa-lab.ru.html"):
            assert f'href="qa-delivery-lab/{filename}" download' in (PAGES / page).read_text(encoding="utf-8")
    assert 'hreflang="ru"' in (PAGES / "qa-lab.html").read_text(encoding="utf-8")
    assert 'href="qa-lab.ru.html"' in (PAGES / "qa-path.ru.html").read_text(encoding="utf-8")


def test_downloaded_lab_reproduces_and_repairs_exactly_one_failure(tmp_path: Path) -> None:
    download = PAGES / "qa-delivery-lab"
    for filename in ("delivery.py", "check_delivery.py"):
        shutil.copyfile(download / filename, tmp_path / filename)

    # -E keeps local sibling imports but ignores PYTHONPATH.
    def run_as_student(report: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [sys.executable, "-E", "check_delivery.py", "--report", report],
            cwd=tmp_path,
            capture_output=True,
            text=True,
            timeout=10,
            check=False,
        )

    assert run_as_student("before.json").returncode == 1
    before = json.loads((tmp_path / "before.json").read_text(encoding="utf-8"))
    assert before["tests_run"] == 6
    assert before["passed"] is False
    assert before["failed_tests"] == ["test_at_threshold"]
    assert not before["errors"]
    source = tmp_path / "delivery.py"
    starter = source.read_text(encoding="utf-8")
    assert starter.count("subtotal > FREE_FROM") == 1
    source.write_text(starter.replace("subtotal > FREE_FROM", "subtotal >= FREE_FROM"), encoding="utf-8")
    assert run_as_student("after.json").returncode == 0
    after = json.loads((tmp_path / "after.json").read_text(encoding="utf-8"))
    assert after["tests_run"] == 6 and after["passed"]
    assert not after["failed_tests"] and not after["errors"]
    assert run_as_student("before.json").returncode == 2
    assert json.loads((tmp_path / "before.json").read_text(encoding="utf-8")) == before
