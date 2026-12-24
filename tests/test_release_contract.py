"""Regression guards for the catalog's first paint and Pages privileges."""

import re
from pathlib import Path
from typing import Any
from urllib.parse import urlsplit

import pytest
import yaml

from tests.load_scripts import load_script

ROOT = Path(__file__).resolve().parents[1]


def workflows(name: str) -> dict[str, Any]:
    settings: dict[str, Any] = yaml.safe_load((ROOT / ".github" / "workflows" / name).read_text(encoding="utf-8"))["jobs"]
    return settings


def test_only_pages_deployment_can_write_pages_or_request_oidc() -> None:
    jobs = workflows("validate.yml")
    assert jobs["validate"]["permissions"] == {"contents": "read"}
    deployment = jobs["deploy-pages"]
    assert deployment["permissions"] == {"pages": "write", "id-token": "write"}
    assert set(deployment["needs"]) == {"validate", "package-smoke"}
    assert "refs/heads/main" in deployment["if"]
    assert jobs["validate"]["steps"][0]["with"]["persist-credentials"] is False


def test_package_check_is_required_on_linux_and_windows() -> None:
    job = workflows("validate.yml")["package-smoke"]
    assert job["permissions"] == {"contents": "read"}
    assert set(job["strategy"]["matrix"]["os"]) == {"ubuntu-24.04", "windows-latest"}
    assert job["steps"][0]["with"]["persist-credentials"] is False
    run = job["steps"][-1]["run"]
    assert "scripts/check_installed_package.py dist/*.whl dist/*.tar.gz" in run

    npm_steps = [step for step in job["steps"] if "npm.cmd" in step.get("run", "")]
    assert npm_steps == [{
        "name": "Test the npm CLI on Windows",
        "if": "runner.os == 'Windows'",
        "working-directory": "npm",
        "shell": "pwsh",
        "run": "npm.cmd test",
    }]


def test_codeql_checkout_has_no_saved_credentials() -> None:
    job = workflows("codeql.yml")["analyze"]
    assert job["permissions"] == {"contents": "read", "actions": "read", "security-events": "write"}
    assert job["steps"][0]["with"]["persist-credentials"] is False


def test_catalog_first_paint_does_not_block_on_fonts_or_shared_script() -> None:
    html = (ROOT / "docs" / "index.html").read_text(encoding="utf-8")
    assert "fonts.googleapis.com" not in html
    assert '<script src="site.js" defer></script>' in html
    assert 'data-i18n="nav_hire">Hire me</a>' in html
    assert 'class="catalog-system-fonts"' in html



def test_academy_routes_use_packaged_favicon() -> None:
    academy = ROOT / "docs" / "academy"
    assert (academy / "academy-icon.svg").is_file()
    assert all('rel="icon" href="academy-icon.svg"' in page.read_text(encoding="utf-8")
               for page in academy.glob("*.html"))



def test_generated_body_uses_system_fonts_only_on_catalog() -> None:
    def uses_google_fonts(html: str) -> bool:
        links = re.findall(r'<link\b[^>]*\bhref="([^"]+)"', html)
        return any(urlsplit(href).hostname == "fonts.googleapis.com" for href in links)

    page_head = load_script("build_docs.py").page_head
    catalog = page_head("Catalog", "Skills", "https://example.org/", system_fonts=True)
    elsewhere = page_head("Guide", "Skills", "https://example.org/guide")
    assert '<body data-theme="dark" class="catalog-system-fonts">' in catalog
    assert not uses_google_fonts(catalog)
    assert '<body data-theme="dark">' in elsewhere
    assert uses_google_fonts(elsewhere)


def test_pypi_cannot_publish_unverified_artifacts_or_skip_existing_version() -> None:
    jobs = workflows("pypi.yml")
    source = (ROOT / ".github/workflows/pypi.yml").read_text("utf-8")
    config = yaml.safe_load(source)
    assert set(config[True]) == {"workflow_dispatch"}
    assert config[True]["workflow_dispatch"]["inputs"]["publish"]["default"] is False
    build, publish = jobs["build"], jobs["publish"]
    assert build["permissions"] == {"contents": "read", "actions": "read"}
    assert build["steps"][0]["with"]["persist-credentials"] is False
    assert "refs/heads/main" in build["if"]
    assert publish["needs"] == "build" and publish["environment"] == "pypi"
    assert publish["permissions"] == {"id-token": "write"}
    assert "inputs.publish" in publish["if"] and "vars.PUBLISH_TO_PYPI" in publish["if"]
    assert "PYPI_API_TOKEN" not in source
    checks = {step["name"]: (i, step) for i, step in enumerate(build["steps"]) if "name" in step}
    version_index, tag = checks["Require tag to match the package version"]
    unused_index, unused = checks["Require an unused public PyPI version"]
    gate_index, gate = checks["Require green Validate and CodeQL for this main commit"]
    build_index, _ = checks["Build package"]
    smoke_index, test = checks["Test the wheel and sdist outside the checkout"]
    artifact_index, uploader = checks["Upload tested distribution"]
    assert version_index < unused_index < gate_index < build_index < smoke_index < artifact_index
    assert 'scripts/check_release_version.py "${RELEASE_TAG#v}"' in unused["run"]
    assert 'os.environ["RELEASE_TAG"] != expected' in tag["run"]
    assert 'test "$tagged" = "$GITHUB_SHA"' in tag["run"]
    assert 'test "$main_sha" = "$GITHUB_SHA"' in gate["run"]
    assert "release_ci_gate.py" in gate["run"] and "validate.yml codeql.yml" in gate["run"]
    assert "pyproject.toml" in tag["run"]
    assert 'dist/*.whl' in test["run"] and 'dist/*.tar.gz' in test["run"]
    assert "scripts/check_installed_package.py" in test["run"]
    assert uploader["with"]["name"] == publish["steps"][0]["with"]["name"]
    assert "sha256sum --check --strict" in publish["steps"][1]["run"]
    assert "with" not in publish["steps"][-1]


def test_ci_gate_rejects_unrelated_and_rerun_status() -> None:
    gate = load_script("release_ci_gate.py").require_success
    sha = "a" * 40
    passed = {
        "id": 11, "run_number": 2, "run_attempt": 1, "path": ".github/workflows/validate.yml",
        "event": "push", "head_branch": "main", "head_sha": sha,
        "status": "completed", "conclusion": "success",
    }
    assert gate({"workflow_runs": [passed]}, "validate.yml", sha) == 11
    for changes in (
        {"head_sha": "b" * 40}, {"event": "pull_request"}, {"head_branch": "other"},
        {"path": ".github/workflows/other.yml"}, {"run_attempt": None}, {"conclusion": "cancelled"},
    ):
        with pytest.raises(ValueError):
            gate({"workflow_runs": [{**passed, **changes}]}, "validate.yml", sha)
    rerun = {**passed, "run_attempt": 2, "status": "in_progress", "conclusion": None}
    with pytest.raises(ValueError):
        gate({"workflow_runs": [passed, rerun]}, "validate.yml", sha)


def test_npm_source_tarball_is_not_publishable_under_the_colliding_name() -> None:
    import json

    package = json.loads((ROOT / "npm/package.json").read_text("utf-8"))
    assert package["private"] is True
    assert "postinstall" not in package["scripts"]
    assert "agent-skills" in package["bin"]


def test_catalog_default_is_sorted_without_client_and_roadmaps_are_not_inline() -> None:
    import re

    html = (ROOT / "docs" / "index.html").read_text(encoding="utf-8")
    assert len(html.encode("utf-8")) <= 300_000  # uncompressed first-document budget
    scores = [int(value) for value in re.findall(r'data-score="([0-9]+)"', html)]
    assert len(scores) >= 100
    assert scores == sorted(scores, reverse=True)
    assert f"{len(scores)} of {len(scores)} shown" in html
    assert "var RM_DATA" not in html
    assert "fetch('roadmaps.json')" in html
    assert 'id="catalog-roadmap-status" role="status"' in html


def test_readmes_pin_the_same_reviewed_portable_onboarding_revision() -> None:
    pins = []
    for file, language in (("README.md", "en"), ("README.ru.md", "ru")):
        text = (ROOT / file).read_text(encoding="utf-8")
        found = re.findall(r"git checkout --detach ([0-9a-f]{40})", text)
        assert len(found) == 2 and found[0] == found[1]
        assert f"export --name pytest --target portable-pytest-{language} --language {language}" in text
        assert "e1edfe0478a7377fa4f4a107ade2057b0d8f8e25" not in text
        pins.append(found[0])
    assert pins[0] == pins[1]
