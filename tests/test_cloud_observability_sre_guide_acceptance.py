"""Execute the documented offline checkpoints from guides 04–06."""

import json
import os
import re
import subprocess
import sys
from pathlib import Path

import pytest

GUIDES = Path(__file__).resolve().parents[1] / "roadmaps/guides"


def _read(number: str, marker: str, lang: str) -> str:
    (guide,) = GUIDES.glob(f"{number}_*.md")
    document = guide.read_text(encoding="utf-8")
    match = re.search(rf"^<!-- {marker} -->\n```{lang}\n(.*?)^```$", document, re.M | re.S)
    assert match is not None, (number, marker)
    return match.group(1)


def _run(tmp: Path, *cmd: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(cmd, cwd=tmp, capture_output=True, text=True, check=False, timeout=20)


def test_map04_service_and_probe_contract(tmp_path: Path) -> None:
    manifest = tmp_path / "objects.json"
    manifest.write_text(_read("04", "map04-objects", "json"), encoding="utf-8")
    (tmp_path / "check.py").write_text(_read("04", "map04-check", "python"), encoding="utf-8")
    valid = _run(tmp_path, sys.executable, "-I", "check.py")
    assert valid.returncode == 0, valid.stderr
    assert valid.stdout.strip() == "Service and readiness contract OK"
    decoded = json.loads(manifest.read_text(encoding="utf-8"))
    decoded["service"]["spec"]["ports"][0]["targetPort"] = "mismatch"
    manifest.write_text(json.dumps(decoded), encoding="utf-8")
    invalid = _run(tmp_path, sys.executable, "-I", "check.py")
    assert invalid.returncode != 0
    assert "AssertionError" in invalid.stderr


def test_map05_promtool_rules(tmp_path: Path) -> None:
    promtool = os.environ.get("GUIDE_MAPS_PROMTOOL")
    if not promtool:
        pytest.skip("set GUIDE_MAPS_PROMTOOL to a local promtool binary")
    assert Path(promtool).is_absolute()
    rules = tmp_path / "alerts.yml"
    source = _read("05", "map05-rules", "yaml")
    rules.write_text(source, encoding="utf-8")
    (tmp_path / "alerts.test.yml").write_text(_read("05", "map05-tests", "yaml"), encoding="utf-8")
    for command in (["check", "rules", "alerts.yml"], ["test", "rules", "alerts.test.yml"]):
        result = _run(tmp_path, promtool, *command)
        assert result.returncode == 0, result.stdout + result.stderr
    rules.write_text(source.replace("> 0.1", "> 0.3"), encoding="utf-8")
    mutation = _run(tmp_path, promtool, "test", "rules", "alerts.test.yml")
    assert mutation.returncode != 0
    assert "SyntheticErrorRatioHigh" in mutation.stderr + mutation.stdout


def test_map06_two_window_budget(tmp_path: Path) -> None:
    fixture = tmp_path / "burn.py"
    fixture.write_text(_read("06", "map06-burn", "python"), encoding="utf-8")
    result = _run(tmp_path, sys.executable, "-I", "burn.py")
    assert result.returncode == 0, result.stderr
    assert result.stdout.strip() == "Two-window decision OK"
