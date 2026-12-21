"""Run the idempotency key store: documented demo output, replay, conflicts, failure release and TTL."""

from __future__ import annotations

import re
import runpy
import subprocess
import sys
from collections.abc import Callable
from pathlib import Path
from typing import Any

import pytest

SKILL = Path(__file__).resolve().parents[1] / ".claude/skills/backend/idempotency-keys"
FENCE = re.compile(r"(?m)^\x60\x60\x60(\w+)\n([\s\S]*?)^\x60\x60\x60$")


def _fences(edition: str) -> list[tuple[str, str]]:
    return FENCE.findall((SKILL / edition).read_text(encoding="utf-8"))


def _blocks() -> dict[str, str]:
    english = _fences("SKILL.md")
    texts = [source for language, source in english if language == "text"]
    return {
        "requests": texts[0],
        "python": next(source for language, source in english if language == "python"),
        "output": texts[1],
        "states": texts[2],
    }


def test_both_editions_share_identical_code_blocks() -> None:
    english = _fences("SKILL.md")
    assert english == _fences("SKILL.ru.md")
    assert [language for language, _ in english] == ["text", "python", "text", "text"]


def test_cli_prints_the_documented_outcomes(tmp_path: Path) -> None:
    blocks = _blocks()
    script = tmp_path / "idempotency.py"
    script.write_text(blocks["python"], encoding="utf-8")
    run = subprocess.run([sys.executable, str(script)], cwd=tmp_path, capture_output=True, text=True, timeout=30, check=False)
    assert run.returncode == 0 and run.stderr == ""
    assert run.stdout.strip() == blocks["output"].strip()
    assert run.stdout.strip().splitlines() == [
        "(201, {'charge_id': 'ch_1'}, 'fresh')",
        "(201, {'charge_id': 'ch_1'}, 'replay')",
        "(422, {'error': 'idempotency key reused with a different request'}, 'conflict')",
        "handler calls: 1",
        "while in flight: (409, {'error': 'request with this idempotency key is still in progress'})",
        "slow: (200, {'refund': 'rf_1'}, 'fresh')",
        "after ttl: (201, {'charge_id': 'ch_2'}, 'fresh')",
        "handler calls: 2",
    ]
    for needle in ("Idempotency-Key: key-1", "409 request with this key is still in progress", "fresh, key expired"):
        assert needle in blocks["requests"], needle


def _handler() -> tuple[Callable[[], tuple[int, dict[str, Any]]], dict[str, int]]:
    counter = {"n": 0}

    def handle() -> tuple[int, dict[str, Any]]:
        counter["n"] += 1
        return 201, {"charge_id": f"ch_{counter['n']}"}

    return handle, counter


def test_replay_conflict_and_in_flight_states(tmp_path: Path) -> None:
    script = tmp_path / "idempotency.py"
    script.write_text(_blocks()["python"], encoding="utf-8")
    module = runpy.run_path(str(script))
    store_type = module["IdempotencyStore"]
    store = store_type()
    handle, counter = _handler()

    assert store.run("key-1", "charge:42:100", 0.0, handle) == (201, {"charge_id": "ch_1"}, "fresh")
    assert store.run("key-1", "charge:42:100", 5.0, handle) == (201, {"charge_id": "ch_1"}, "replay")
    assert store.run("key-1", "charge:42:200", 6.0, handle) == (
        422,
        {"error": "idempotency key reused with a different request"},
        "conflict",
    )
    assert counter["n"] == 1

    seen: dict[str, tuple[int, dict[str, Any], str]] = {}

    def slow_refund() -> tuple[int, dict[str, Any]]:
        seen["inner"] = store.run("key-2", "refund:7", 1.0, handle)
        seen["different"] = store.run("key-2", "refund:8", 1.0, handle)
        return 200, {"refund": "rf_1"}

    assert store.run("key-2", "refund:7", 1.0, slow_refund) == (200, {"refund": "rf_1"}, "fresh")
    assert seen["inner"] == (
        409,
        {"error": "request with this idempotency key is still in progress"},
        "conflict",
    )
    assert seen["different"] == (
        422,
        {"error": "idempotency key reused with a different request"},
        "conflict",
    )
    assert store.run("key-2", "refund:7", 2.0, handle) == (200, {"refund": "rf_1"}, "replay")
    assert store.run("key-2", "refund:8", 2.0, handle)[0] == 422 and store.run("key-2", "refund:8", 2.0, handle)[2] == "conflict"
    assert counter["n"] == 1

    assert store.run("key-3", "fresh:1", 0.0, handle) == (201, {"charge_id": "ch_2"}, "fresh")
    assert store.run("key-3", "fresh:1", 1.0, handle) == (201, {"charge_id": "ch_2"}, "replay")


def test_exception_releases_the_key_and_ttl_expires_it(tmp_path: Path) -> None:
    script = tmp_path / "idempotency.py"
    script.write_text(_blocks()["python"], encoding="utf-8")
    module = runpy.run_path(str(script))
    store_type = module["IdempotencyStore"]
    store = store_type()
    handle, counter = _handler()
    attempts = {"n": 0}

    def failing() -> tuple[int, dict[str, Any]]:
        attempts["n"] += 1
        raise RuntimeError("gateway timeout")

    with pytest.raises(RuntimeError, match="gateway timeout"):
        store.run("key-fail", "fp", 0.0, failing)
    assert attempts["n"] == 1
    assert store.run("key-fail", "fp", 1.0, handle) == (201, {"charge_id": "ch_1"}, "fresh")
    assert store.run("key-fail", "fp", 2.0, handle)[2] == "replay"
    assert counter["n"] == 1

    store2 = store_type()
    handle2, counter2 = _handler()
    assert store2.run("k", "fp", 0.0, handle2)[2] == "fresh"
    assert store2.run("k", "fp", 86400.0, handle2)[2] == "replay"  # exactly 24 h is still inside the TTL
    assert store2.run("k", "fp", 86400.5, handle2) == (201, {"charge_id": "ch_2"}, "fresh")
    assert counter2["n"] == 2

    short = store_type(ttl=10)
    handle3, counter3 = _handler()
    assert short.run("a", "fp", 0.0, handle3)[2] == "fresh"
    assert short.run("a", "fp", 10.0, handle3)[2] == "replay"
    assert short.run("a", "fp", 10.25, handle3)[2] == "fresh"
    assert counter3["n"] == 2

    states = _blocks()["states"]
    for needle in ("409 Conflict", "422 Unprocessable Content", "replay stored status + body", "older than TTL (24 h)", "exception propagates"):
        assert needle in states, needle
