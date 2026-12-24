"""Regression checks for package identity and the public release preflight."""

from __future__ import annotations

import json
import re
from email.message import Message
from pathlib import Path
from unittest.mock import MagicMock
from urllib.error import HTTPError, URLError

import pytest
from click.testing import CliRunner

from claude_skills import __version__
from claude_skills.cli import cli
from tests.load_scripts import load_script

ROOT = Path(__file__).resolve().parents[1]


def test_sdk_cli_and_private_npm_version_match_source_metadata() -> None:
    pyproject = (ROOT / "pyproject.toml").read_text(encoding="utf-8")
    match = re.search(r'^version = "([^"]+)"$', pyproject, re.MULTILINE)
    assert match is not None
    npm = json.loads((ROOT / "npm/package.json").read_text(encoding="utf-8"))
    assert match.group(1) == __version__ == npm["version"]
    assert npm["private"] is True
    result = CliRunner().invoke(cli, ["--version"])
    assert result.exit_code == 0
    assert result.output.strip().endswith(f"version {__version__}")


@pytest.fixture
def check_version():
    return load_script("check_release_version.py")


def test_unregistered_version_requires_exact_public_404(check_version, monkeypatch: pytest.MonkeyPatch) -> None:
    fetch = MagicMock(side_effect=HTTPError("https://pypi.org/", 404, "not found", Message(), None))
    monkeypatch.setattr(check_version, "urlopen", fetch)
    check_version.require_unused("4.1.2")
    fetch.assert_called_once_with("https://pypi.org/pypi/agent-skills-library/4.1.2/json", timeout=20)


@pytest.mark.parametrize("failure", [HTTPError("https://pypi.org/", 500, "server error", Message(), None), URLError("offline"), TimeoutError()])
def test_registry_unavailability_is_not_proof_of_an_unused_version(check_version, monkeypatch: pytest.MonkeyPatch, failure) -> None:
    monkeypatch.setattr(check_version, "urlopen", MagicMock(side_effect=failure))
    with pytest.raises(ValueError, match="PyPI"):
        check_version.require_unused("4.1.2")


def test_existing_version_is_rejected(check_version, monkeypatch: pytest.MonkeyPatch) -> None:
    fetch = MagicMock()
    fetch.return_value.__enter__.return_value.status = 200
    monkeypatch.setattr(check_version, "urlopen", fetch)
    with pytest.raises(ValueError, match="already exists"):
        check_version.require_unused("4.1.1")


def test_unexpected_success_status_does_not_prove_absence(check_version, monkeypatch: pytest.MonkeyPatch) -> None:
    fetch = MagicMock()
    fetch.return_value.__enter__.return_value.status = 204
    monkeypatch.setattr(check_version, "urlopen", fetch)
    with pytest.raises(ValueError, match="Unexpected"):
        check_version.require_unused("4.1.2")


def test_version_with_noncanonical_syntax_never_queries_registry(check_version, monkeypatch: pytest.MonkeyPatch) -> None:
    fetch = MagicMock()
    monkeypatch.setattr(check_version, "urlopen", fetch)
    with pytest.raises(ValueError, match="stable"):
        check_version.require_unused("4.1.2/not-a-version")
    fetch.assert_not_called()
