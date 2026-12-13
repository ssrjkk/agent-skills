"""Run the exact isolated checkpoints in companion guides 07–09."""
from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path

import pytest

GUIDES = Path(__file__).resolve().parents[1] / "roadmaps/guides"
CASES = (
    ("07_Pet_Project_Blueprint.md", "blueprint.py", "HTTP contract OK"),
    ("08_Interview_Prep_Q_and_A.md", "fd_lab.py", "Open descriptor outlives the name"),
    ("09_Incident_Troubleshooting_Playbooks.md", "triage.py", "8 synthetic triage cases OK"),
)


@pytest.mark.parametrize(("guide", "filename", "expected"), CASES)
def test_guide_07_09_local_checkpoint(guide: str, filename: str, expected: str, tmp_path: Path) -> None:
    if guide.startswith("08_") and sys.platform != "linux":
        pytest.skip("The open-file demonstration is documented for Linux")
    [sample] = re.findall(
        r"(?m)^\x60\x60\x60python\n([\s\S]*?)^\x60\x60\x60$",
        (GUIDES / guide).read_text(encoding="utf-8"),
    )
    example = tmp_path / filename
    example.write_text(sample, encoding="utf-8")

    def run() -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [sys.executable, "-I", str(example)], cwd=tmp_path, text=True,
            capture_output=True, timeout=10, check=False,
        )

    result = run()
    assert result.returncode == 0, result.stderr
    assert result.stdout.strip() == expected
    if guide.startswith("07_"):
        buggy = sample.replace('"/missing", (404,', '"/missing", (200,')
    elif guide.startswith("09_"):
        buggy = sample.replace(' and detail == "table full"', "")
    else:
        buggy = sample.replace("        path.unlink()", "        pass")
    assert buggy != sample
    example.write_text(buggy, encoding="utf-8")
    result = run()
    assert result.returncode != 0 and "AssertionError" in result.stderr

