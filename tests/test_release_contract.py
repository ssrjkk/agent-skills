"""Regression guards for the catalog's first paint and Pages privileges."""

from pathlib import Path
from typing import Any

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
    assert deployment["needs"] == "validate"
    assert "refs/heads/main" in deployment["if"]
    assert jobs["validate"]["steps"][0]["with"]["persist-credentials"] is False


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
    page_head = load_script("build_docs.py").page_head
    catalog = page_head("Catalog", "Skills", "https://example.org/", system_fonts=True)
    elsewhere = page_head("Guide", "Skills", "https://example.org/guide")
    assert '<body data-theme="dark" class="catalog-system-fonts">' in catalog
    assert "fonts.googleapis.com" not in catalog
    assert '<body data-theme="dark">' in elsewhere
    assert "fonts.googleapis.com" in elsewhere
