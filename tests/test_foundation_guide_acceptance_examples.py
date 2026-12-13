"""Exercise the exact isolated examples in infrastructure guides 01–03."""

import os
import re
import shutil
import subprocess
from pathlib import Path

import pytest

GUIDES = Path(__file__).resolve().parents[1] / "roadmaps/guides"


def _block(guide: str, marker: str, language: str) -> str:
    text = (GUIDES / guide).read_text(encoding="utf-8")
    pattern = rf"^<!-- {marker} -->\n```{language}\n(.*?)^```$"
    match = re.search(pattern, text, re.M | re.S)
    assert match is not None, (guide, marker, language)
    return match.group(1)


def _run(
    cmd: list[str], tmp_path: Path, env: dict[str, str]
) -> subprocess.CompletedProcess[str]:
    result = subprocess.run(
        cmd, cwd=tmp_path, env=env, text=True, capture_output=True, check=False, timeout=120
    )
    assert result.returncode == 0, result.stdout + result.stderr
    return result


def test_map01_bash_pipefail_contract(tmp_path: Path) -> None:
    bash = shutil.which("bash")
    if not bash or not shutil.which("awk"):
        pytest.skip("Bash and awk are required for Map 01")
    source = _block("01_Linux_and_Networking_Map.md", "map01-acceptance", "bash")
    assert _run([bash, "-c", source], tmp_path, dict(os.environ)).stdout.strip() == "pipeline contract OK"


def test_map02_go_context_contract(tmp_path: Path) -> None:
    go = os.getenv("GUIDE_MAPS_GO")
    if not go:
        pytest.skip("set GUIDE_MAPS_GO to a local Go compiler for Map 02")
    assert Path(go).is_absolute()
    source = _block("02_Coding_and_Containers_Map.md", "map02-acceptance", "go")
    (tmp_path / "work_test.go").write_text(source, encoding="utf-8")
    env = {
        **os.environ,
        "GO111MODULE": "off",
        "GOPROXY": "off",
        "GOSUMDB": "off",
        "GOTOOLCHAIN": "local",
        "GOFLAGS": "",
    }
    assert _run([go, "test", "-count=1", "work_test.go"], tmp_path, env).stdout.startswith("ok")


def test_map03_native_terraform_plan_contract(tmp_path: Path) -> None:
    tf = os.getenv("GUIDE_MAPS_TERRAFORM")
    if not tf:
        pytest.skip("set GUIDE_MAPS_TERRAFORM to a local Terraform 1.11+ binary")
    assert Path(tf).is_absolute()
    guide = "03_CI_CD_and_IaC_Map.md"
    for marker, filename in (("map03-main", "main.tf"), ("map03-checks", "replicas.tftest.hcl")):
        (tmp_path / filename).write_text(_block(guide, marker, "hcl"), encoding="utf-8")
    env = {
        "HOME": str(tmp_path),
        "PATH": os.defpath,
        "TF_IN_AUTOMATION": "1",
        "CHECKPOINT_DISABLE": "1",
    }
    for args in (["fmt", "-check"], ["init", "-backend=false", "-input=false"], ["validate"]):
        _run([tf, *args], tmp_path, env)
    output = _run([tf, "test", "-no-color"], tmp_path, env).stdout
    assert "2 passed, 0 failed" in output
