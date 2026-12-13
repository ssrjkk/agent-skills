"""Read and validate the public catalog at the CLI's network boundary."""

from __future__ import annotations

import http.client
import json
import re
import urllib.error
import urllib.parse
import urllib.request
from typing import Any
from unicodedata import category as unicode_category

import click

REGISTRY_URL = "https://ssrjkk.github.io/agent-skills/skills_catalog.json"
MAX_REGISTRY_BYTES = 2 * 1024 * 1024
REGISTRY_TIMEOUT = 10
_SLUG = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*", re.ASCII)
_LANGUAGE = re.compile(r"[a-zA-Z]{2,8}(?:-[a-zA-Z0-9]{1,8})*", re.ASCII)
_LOCAL_HINT = "Remove --remote to search the local library."


def _unique_object(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    value = dict(pairs)
    if len(value) != len(pairs):
        raise ValueError("Duplicate JSON key")
    return value


def _invalid_constant(_: str) -> None:
    raise ValueError("Invalid JSON constant")


def _printable(value: object, length: int) -> bool:
    return (
        isinstance(value, str)
        and bool(value.strip())
        and len(value) <= length
        and all(char.isprintable() or unicode_category(char) == "Zs" for char in value)
    )


def validate_registry_rows(payload: object) -> list[dict[str, Any]]:
    """Validate the public fields used by search without exposing remote values in errors."""
    entries = payload.get("skills") if isinstance(payload, dict) else payload
    if not isinstance(entries, list):
        raise ValueError("expected a list of skills")

    matchable: list[dict[str, Any]] = []
    seen: set[str] = set()
    for index, entry in enumerate(entries, 1):
        if not isinstance(entry, dict):
            raise ValueError(f"skill #{index}: expected an object")
        name = entry.get("name")
        domain = entry.get("category")
        description = entry.get("description")
        tags = entry.get("tags")
        languages = entry.get("languages")
        path = entry.get("path")
        if not isinstance(name, str) or len(name) > 64 or not _SLUG.fullmatch(name):
            raise ValueError(f"skill #{index}: invalid name")
        if name in seen:
            raise ValueError(f"skill #{index}: duplicate name")
        if not isinstance(domain, str) or len(domain) > 64 or not _SLUG.fullmatch(domain):
            raise ValueError(f"skill #{index}: invalid category")
        if not _printable(description, 1024):
            raise ValueError(f"skill #{index}: invalid description")
        if not isinstance(tags, list) or len(tags) > 64 or not all(_printable(tag, 128) for tag in tags):
            raise ValueError(f"skill #{index}: invalid tags")
        if (
            not isinstance(languages, list)
            or not 1 <= len(languages) <= 16
            or not all(isinstance(lang, str) and len(lang) <= 35 and _LANGUAGE.fullmatch(lang) for lang in languages)
        ):
            raise ValueError(f"skill #{index}: invalid languages")
        directory = f".claude/skills/{domain}/{name}"
        canonical = f"{directory}/SKILL.md"
        if not isinstance(path, str) or path not in (directory, canonical):
            raise ValueError(f"skill #{index}: invalid catalog path")
        seen.add(name)
        matchable.append({
            "name": name, "description": description, "category": domain,
            "tags": tags, "languages": languages, "path": canonical,
        })
    return matchable


class _NoRegistryRedirects(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *_args: Any, **_kwargs: Any) -> None:
        # The CLI reports the configured catalog URL as its source.
        return None


def _open_registry(request: urllib.request.Request) -> Any:
    opener = urllib.request.build_opener(_NoRegistryRedirects())
    return opener.open(request, timeout=REGISTRY_TIMEOUT)


def fetch_remote_catalog(url: str = REGISTRY_URL) -> list[dict[str, Any]]:
    """Download bounded UTF-8 JSON from the configured HTTPS endpoint, without redirects."""
    try:
        origin = urllib.parse.urlsplit(url)
        if (
            origin.scheme != "https"
            or not origin.hostname
            or origin.username is not None
            or origin.password is not None
            or origin.fragment
        ):
            raise ValueError("invalid registry URL")
        # Resolve the port now so malformed endpoint configuration is diagnosed before I/O.
        _ = origin.port
        request = urllib.request.Request(url, headers={"User-Agent": "agent-skills-cli"})
    except ValueError:
        raise click.ClickException(
            f"registry unavailable: expected a direct HTTPS catalog URL. {_LOCAL_HINT}"
        ) from None

    try:
        with _open_registry(request) as response:
            raw = response.read(MAX_REGISTRY_BYTES + 1)
    except urllib.error.HTTPError as error:
        with error:
            if 300 <= error.code < 400:
                raise click.ClickException(
                    f"registry unavailable: HTTP {error.code}; redirects are disabled. {_LOCAL_HINT}"
                ) from None
            raise click.ClickException(f"registry unavailable: HTTP {error.code}. {_LOCAL_HINT}") from None
    except (OSError, http.client.HTTPException):
        raise click.ClickException(f"registry unavailable: connection failed or timed out. {_LOCAL_HINT}") from None

    if len(raw) > MAX_REGISTRY_BYTES:
        raise click.ClickException(f"registry response exceeds the 2 MiB limit. {_LOCAL_HINT}")
    try:
        payload = json.loads(raw.decode("utf-8"), object_pairs_hook=_unique_object, parse_constant=_invalid_constant)
    except (ValueError, RecursionError):
        raise click.ClickException(f"unexpected registry payload: invalid UTF-8 JSON. {_LOCAL_HINT}") from None
    try:
        return validate_registry_rows(payload)
    except ValueError as error:
        raise click.ClickException(f"unexpected registry payload: {error}. {_LOCAL_HINT}") from None
