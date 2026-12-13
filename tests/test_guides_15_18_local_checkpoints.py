"""Execute the isolated companion-guide checkpoints for guides 15–18."""
from __future__ import annotations

import os
import re
import subprocess
import sys
from pathlib import Path

import pytest

GUIDES = Path(__file__).resolve().parents[1] / "roadmaps/guides"
CASES = (
    (
        "15_DevOps_Resume_and_Portfolio_Guide.md", "check_evidence.py", "python",
        "Synthetic: 12.0s -> 9.0s; reduction 25.0%",
        "(baseline - new) / baseline", "(baseline - new) / new",
    ),
    (
        "16_Custom_K8s_Operators_and_IDP_Backstage_Map.md", "plan.go", "go",
        "Reconcile decisions OK", 'return "noop"', 'return "update"',
    ),
    (
        "17_BareMetal_K8s_Talos_and_Cilium_BGP_Map.md", "verify_pool.py", "python",
        "Documentation pool checks OK", "not any(pool.overlaps(net) for net in occupied)", "True",
    ),
    (
        "18_MultiCluster_Federation_and_Global_Traffic_Map.md", "route_policy.py", "python",
        "Route policy cases OK", "standby_ready and standby_allowed", "standby_ready",
    ),
)


@pytest.mark.parametrize(("guide", "filename", "language", "expected", "needle", "replacement"), CASES)
def test_guide_15_18_local_checkpoint(
    guide: str, filename: str, language: str, expected: str, needle: str, replacement: str, tmp_path: Path,
) -> None:
    [sample] = re.findall(
        rf"(?m)^\x60\x60\x60{language}\n([\s\S]*?)^\x60\x60\x60$",
        (GUIDES / guide).read_text(encoding="utf-8"),
    )
    if language == "go" and os.environ.get("RUN_COMPANION_16_GO") != "1":
        pytest.skip("Set RUN_COMPANION_16_GO=1 with the Go compiler on PATH")
    env = {**os.environ, "GOPROXY": "off", "GOSUMDB": "off", "GOTOOLCHAIN": "local"}
    args = [sys.executable, "-I", filename] if language == "python" else ["go", "run", filename]
    example = tmp_path / filename

    def run(source: str) -> subprocess.CompletedProcess[str]:
        example.write_text(source, encoding="utf-8")
        return subprocess.run(args, env=env, cwd=tmp_path, text=True, capture_output=True, timeout=120, check=False)

    result = run(sample)
    assert result.returncode == 0, result.stderr
    assert result.stdout.strip() == expected
    assert needle in sample
    result = run(sample.replace(needle, replacement))
    if guide.startswith("15_"):
        assert result.returncode == 0 and "reduction 33.3%" in result.stdout
    else:
        assert result.returncode != 0
        assert any(label in result.stderr for label in ("AssertionError", "panic:"))

