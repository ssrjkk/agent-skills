import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
DEMO = ROOT / "examples" / "first-skill" / "run.py"


@pytest.mark.parametrize(
    ("args", "code", "lines"),
    [
        ([], 0, [
            "Before: 3000 RUB subtotal -> 299 RUB shipping (expected 0 RUB)",
            "Before: 2/3 checks passed",
            "After:  3/3 checks passed",
        ]),
        (["--variant", "observed"], 1, [
            "Before: 3000 RUB subtotal -> 299 RUB shipping (expected 0 RUB)",
            "Before: 2/3 checks passed",
        ]),
        (["--variant", "fixed"], 0, ["After:  3/3 checks passed"]),
    ],
)
def test_first_skill_demo_runs_without_package_or_current_working_directory(tmp_path, args, code, lines):
    result = subprocess.run(
        [sys.executable, "-I", "-S", str(DEMO), *args],
        cwd=tmp_path, capture_output=True, text=True, check=False, timeout=10,
    )
    assert result.returncode == code
    assert result.stdout.splitlines() == lines
    assert result.stderr == ""
    assert list(tmp_path.iterdir()) == []
