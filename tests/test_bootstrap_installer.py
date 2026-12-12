"""Check installer boundaries without touching a user's Python or network."""
from __future__ import annotations

import os
import shutil
import subprocess
from pathlib import Path

import pytest

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "install.sh"
REV = "a" * 40
pytestmark = pytest.mark.skipif(shutil.which("bash") is None or os.name == "nt", reason="POSIX bootstrap")


def run(*args: str, env: dict[str, str] | None = None) -> subprocess.CompletedProcess[str]:
    return subprocess.run(["bash", str(SCRIPT), *args], env=env, text=True, capture_output=True, check=False, timeout=15)


def test_help_and_mutable_ref_rejected(tmp_path):
    assert run("--help").returncode == 0
    target = tmp_path / "unused"
    result = run("main", str(target))
    assert result.returncode == 2
    assert "full lowercase Git commit SHA" in result.stderr
    assert not target.exists()


def test_existing_sdk_install_is_not_overwritten(tmp_path):
    target = tmp_path / "installed"
    target.mkdir()
    marker = target / "keep"
    marker.write_text("original", encoding="utf-8")
    result = run(REV, str(target))
    assert result.returncode != 0
    assert "Refusing to replace" in result.stderr
    assert marker.read_text(encoding="utf-8") == "original"


def test_wrong_commit_does_not_begin_installation(tmp_path):
    bin_dir = tmp_path / "bin"
    bin_dir.mkdir()
    git = bin_dir / "git"
    git.write_text("#!/bin/sh\ncase \"$3\" in\n rev-parse) printf '%s\\n' " + ("b" * 40) + " ;;\nesac\n", encoding="utf-8")
    git.chmod(0o700)
    target = tmp_path / "unused"
    result = run(REV, str(target), env={**os.environ, "PATH": os.pathsep.join([str(bin_dir), os.environ["PATH"]])})
    assert result.returncode != 0
    assert "did not match" in result.stderr
    assert not target.exists()
