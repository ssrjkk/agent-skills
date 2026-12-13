"""Execute the exact offline checkpoints documented in the two guide pages."""

import re
import subprocess
import sys
from pathlib import Path

import pytest

GUIDES = Path(__file__).resolve().parents[1] / "roadmaps" / "guides"


@pytest.mark.parametrize(
    ("filename", "expected"),
    [
        (
            "13_Cloud_Security_IAM_and_FinOps_Map.md",
            "Evidence: exact fixture identity; total 80.00; unallocated 12.5%",
        ),
        (
            "20_HandsOn_Troubleshooting_Simulator_Guide.md",
            "compare memory history and limits\n"
            "compare service selector and ready pods\n"
            "verify the normal client request",
        ),
    ],
)
def test_documented_local_checkpoint(filename: str, expected: str, tmp_path: Path) -> None:
    markdown = (GUIDES / filename).read_text(encoding="utf-8")
    (code,) = re.findall(r"(?ms)^```python\n(.*?)^```$", markdown)
    result = subprocess.run(
        [sys.executable, "-c", code],
        cwd=tmp_path,
        timeout=5,
        check=True,
        capture_output=True,
        text=True,
    )
    assert result.stdout.strip() == expected
    assert not result.stderr
