"""Run exact isolated checks from companion guides 11, 12 and 14."""

import re
import subprocess
import sys
from pathlib import Path

import pytest

GUIDES = Path(__file__).resolve().parents[1] / "roadmaps/guides"


@pytest.mark.parametrize(
    ("number", "marker", "expected", "original", "regression"),
    [
        (
            "11", "map11-capacity", "capacity assumptions checked",
            "sum(replicas) - max(replicas)", "sum(replicas) - min(replicas)",
        ),
        (
            "12", "map12-budget", "SLO accounting checked",
            'return None, "no data"', 'return 0, "within SLO"',
        ),
        (
            "14", "map14-compare", "comparison protocol checked",
            "if protocol(baseline) != protocol(candidate):", "if False:",
        ),
    ],
)
def test_resilience_guide_examples_detect_regressions(
    number: str, marker: str, expected: str, original: str, regression: str, tmp_path: Path,
) -> None:
    (guide,) = GUIDES.glob(f"{number}_*.md")
    text = guide.read_text(encoding="utf-8")
    match = re.search(rf"^<!-- {marker} -->\n```python\n(.*?)^```$", text, re.M | re.S)
    assert match is not None
    source = match.group(1)
    fixture = tmp_path / "fixture.py"
    fixture.write_text(source, encoding="utf-8")

    def execute() -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [sys.executable, "-I", str(fixture)], cwd=tmp_path, capture_output=True,
            text=True, check=False, timeout=15,
        )

    run = execute()
    assert run.returncode == 0, run.stdout + run.stderr
    assert run.stdout.strip() == expected
    assert source.count(original) == 1
    fixture.write_text(source.replace(original, regression), encoding="utf-8")
    invalid = execute()
    assert invalid.returncode != 0
    assert "AssertionError" in invalid.stderr
