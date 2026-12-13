"""Exercise the remote-search boundary using ordinary invalid responses, without network I/O."""

from __future__ import annotations

import json
from email.message import Message
from http.client import IncompleteRead
from io import BytesIO
from pathlib import Path
from typing import Any
from urllib.error import HTTPError
from urllib.request import BaseHandler, ProxyHandler, Request, build_opener
from urllib.response import addinfourl

import click
import pytest
from click.testing import CliRunner, Result

from claude_skills import registry
from claude_skills.cli import cli

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_ROW: dict[str, Any] = {
    "name": "pytest",
    "category": "qa",
    "description": "Test boundary cases with fixtures.",
    "tags": ["python", "fixtures"],
    "languages": ["en", "ru"],
    "path": ".claude/skills/qa/pytest/SKILL.md",
}


class Response:
    def __init__(self, body: bytes):
        self.body = body
        self.read_sizes: list[int] = []
        self.closed = False

    def __enter__(self) -> Response:
        return self

    def __exit__(self, *exc: object) -> None:
        self.closed = True

    def read(self, size: int) -> bytes:
        self.read_sizes.append(size)
        return self.body[:size]


def replace_http(monkeypatch: pytest.MonkeyPatch, body: bytes) -> Response:
    response = Response(body)

    def open_registry(request: Request) -> Response:
        assert request.full_url == registry.REGISTRY_URL
        return response

    monkeypatch.setattr(registry, "_open_registry", open_registry)
    return response


def run_search() -> Result:
    return CliRunner().invoke(cli, ["search", "pytest", "--domain", "qa", "--limit", "1", "--remote"])


def test_real_checked_in_registry_can_be_searched(monkeypatch: pytest.MonkeyPatch) -> None:
    sample = ROOT / "docs/skills_catalog.json"
    response = replace_http(monkeypatch, sample.read_bytes())
    result = run_search()
    assert result.exit_code == 0, result.output
    assert DEFAULT_ROW["path"] in result.output
    assert response.closed and response.read_sizes == [registry.MAX_REGISTRY_BYTES + 1]


def test_legacy_list_and_path_are_normalized() -> None:
    older = {**DEFAULT_ROW, "path": ".claude/skills/qa/pytest"}
    result = registry.validate_registry_rows([older])
    assert result == [DEFAULT_ROW]


@pytest.mark.parametrize(
    ("row", "diagnostic"),
    [
        ({}, "invalid name"),
        ({**DEFAULT_ROW, "description": None}, "invalid description"),
        ({**DEFAULT_ROW, "description": "Two\nlines"}, "invalid description"),
        ({**DEFAULT_ROW, "category": ""}, "invalid category"),
        ({**DEFAULT_ROW, "tags": [1]}, "invalid tags"),
        ({**DEFAULT_ROW, "path": "not-a-catalog-path"}, "invalid catalog path"),
        ({**DEFAULT_ROW, "languages": "en"}, "invalid languages"),
        ({**DEFAULT_ROW, "languages": [""]}, "invalid languages"),
        ("not an object", "expected an object"),
    ],
)
def test_invalid_record_reports_clean_error_before_partial_results(
    monkeypatch: pytest.MonkeyPatch, row: object, diagnostic: str
) -> None:
    first = {**DEFAULT_ROW, "name": "pytest-first", "path": ".claude/skills/qa/pytest-first/SKILL.md"}
    response = replace_http(monkeypatch, json.dumps({"skills": [first, row]}).encode())
    result = run_search()
    assert result.exit_code == 1 and response.closed
    assert f"skill #2: {diagnostic}" in result.output
    assert "Remove --remote" in result.output
    assert "Search Results" not in result.output and "Traceback" not in result.output


def test_duplicate_registry_records_are_rejected(monkeypatch: pytest.MonkeyPatch) -> None:
    replace_http(monkeypatch, json.dumps({"skills": [DEFAULT_ROW, DEFAULT_ROW]}).encode())
    result = run_search()
    assert result.exit_code == 1
    assert "skill #2: duplicate name" in result.output


@pytest.mark.parametrize(
    "body", [b"not JSON", b"\xff", b'{"skills":[],"skills":[]}', b'{"skills":[],"count":NaN}']
)
def test_invalid_utf8_or_json_is_a_clean_error(monkeypatch: pytest.MonkeyPatch, body: bytes) -> None:
    replace_http(monkeypatch, body)
    result = run_search()
    assert result.exit_code == 1
    assert "invalid UTF-8 JSON" in result.output and "Traceback" not in result.output


def test_response_is_read_up_to_one_byte_beyond_limit(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(registry, "MAX_REGISTRY_BYTES", 32)
    response = replace_http(monkeypatch, b" " * 4096)
    result = run_search()
    assert result.exit_code == 1 and response.closed
    assert "response exceeds" in result.output
    assert response.read_sizes == [33]


@pytest.mark.parametrize(
    ("failure", "diagnostic"),
    [
        (HTTPError(registry.REGISTRY_URL, 503, "Service Unavailable", Message(), None), "HTTP 503"),
        (TimeoutError(), "connection failed or timed out"),
        (IncompleteRead(b""), "connection failed or timed out"),
    ],
)
def test_transport_errors_are_actionable(monkeypatch: pytest.MonkeyPatch, failure: Exception, diagnostic: str) -> None:
    def fail(*_args: Any, **_kwargs: Any) -> None:
        raise failure

    monkeypatch.setattr(registry, "_open_registry", fail)
    result = run_search()
    assert result.exit_code == 1
    assert diagnostic in result.output
    assert "Remove --remote" in result.output and "Traceback" not in result.output


def test_registry_reports_relocation_without_following_it(monkeypatch: pytest.MonkeyPatch) -> None:
    visits: list[str] = []
    body = BytesIO()

    class RelocatedResponse(addinfourl):
        msg = "Found"

    class CatalogTransport(BaseHandler):
        handler_order = 400  # fixture wins over the default HTTPS transport

        def https_open(self, request: Request) -> addinfourl:
            visits.append(request.full_url)
            headers = Message()
            headers["Location"] = "/agent-skills/new-catalog.json"
            assert request.timeout == registry.REGISTRY_TIMEOUT
            return RelocatedResponse(body, headers, request.full_url, 302)

    def fixture_opener(*handlers: BaseHandler) -> Any:
        return build_opener(ProxyHandler({}), CatalogTransport(), *handlers)

    monkeypatch.setattr("urllib.request.build_opener", fixture_opener)
    result = run_search()
    assert result.exit_code == 1, result.output
    assert "HTTP 302; redirects are disabled" in result.output
    assert "Remove --remote" in result.output
    assert visits == [registry.REGISTRY_URL]
    assert body.closed


@pytest.mark.parametrize("endpoint", ["http://catalog.example/catalog.json", "https://[example"])
def test_registry_requires_a_well_formed_https_endpoint_without_request(
    monkeypatch: pytest.MonkeyPatch, endpoint: str
) -> None:
    def must_not_request(_request: Request) -> None:
        pytest.fail("Invalid registry endpoint reached the transport")

    monkeypatch.setattr(registry, "_open_registry", must_not_request)
    with pytest.raises(click.ClickException, match="expected a direct HTTPS catalog URL"):
        registry.fetch_remote_catalog(endpoint)
