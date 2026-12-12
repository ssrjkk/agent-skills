"""Exercise cold/warm accounting without contacting a model during CI."""
from __future__ import annotations

from typing import Any

import pytest

from tests.load_scripts import SCRIPTS, load_script


@pytest.fixture
def pilot(monkeypatch: pytest.MonkeyPatch) -> Any:
    monkeypatch.syspath_prepend(str(SCRIPTS))
    return load_script("margins_cache_pilot.py")


def usage(cache: int, total: int = 100) -> dict[str, Any]:
    return {"usage": {
        "prompt_tokens": total, "completion_tokens": 25,
        "prompt_tokens_details": {"cached_tokens": cache},
    }}


def test_cache_accounting_rejects_unverified_state_and_missing_usage(pilot: Any) -> None:
    assert pilot.verify_usage(usage(0), False) == (100, 25, 0)
    assert pilot.verify_usage(usage(99), True) == (100, 25, 99)
    for response, warm in [(usage(0), True), (usage(50), False), (usage(100), True),
                           ({"tokens_cached": 100}, True)]:
        with pytest.raises(ValueError):
            pilot.verify_usage(response, warm)
    with pytest.raises(ValueError):
        pilot.verify_erase({"id_slot": False, "n_erased": 0})


def test_primes_independently_and_records_overhead_and_failures(pilot: Any) -> None:
    primed = False
    erases = 0
    primes = 0

    def erase() -> dict[str, int]:
        nonlocal primed, erases
        primed = False
        erases += 1
        return {"id_slot": 0, "n_erased": 0}

    def complete(_arm: str, payload: dict[str, Any]) -> dict[str, Any]:
        nonlocal primed, primes
        assert payload["cache_prompt"] is True and payload["id_slot"] == 0
        cached = 99 if primed else 0
        if payload["max_tokens"] == 1:
            assert not primed
            primed = True
            primes += 1
        return {**usage(cached), "choices": [{"message": {"content": "Not JSON"}}]}

    result = pilot.run("Qwen test", "llama test", 1, 43, erase, complete, "a" * 40)
    assert erases == len(result["samples"]) == 24
    assert primes == 12
    for states in result["summary"].values():
        assert states["cold"]["median_cached_input_tokens"] == 0
        assert states["warm"]["median_cached_input_tokens"] == 99
        assert states["cold"]["median_warmup_ms"] is None
        assert states["warm"]["median_warmup_ms"] is not None
        assert states["warm"]["tests_passed"] == 0 < states["warm"]["tests_total"]
    assert result["cave_transform_verified"] is False


def test_proxy_audit_requires_only_matching_requests(pilot: Any, tmp_path: Any) -> None:
    import sqlite3

    store = tmp_path / "pilot.sqlite"
    with sqlite3.connect(store) as db:
        db.execute("""CREATE TABLE requests (
            status_code, request_hash_complete, raw_request_sha256,
            transformed_request_sha256, compression_eligible, compression_ratio
        )""")
        db.executemany("INSERT INTO requests VALUES (?,?,?,?,?,?)",
                       [(200, 1, "a", "a", 0, 0), (200, 1, "b", "b", 0, 0)])
    report: dict[str, Any] = {"caveman_commit": "a" * 40, "samples": [{"cache": "warm", "arm": "caveman"}]}
    pilot.apply_proxy_audit(report, store)
    assert report["cave_audit"]["requests"] == 2
    assert report["cave_audit"]["unchanged_hashes"] == 2
    assert not report["cave_transform_verified"]
    with pytest.raises(ValueError):
        pilot.proxy_audit(store, 1)


def test_measured_cache_evidence_reconciles_to_samples() -> None:
    import json
    from pathlib import Path

    root = Path(__file__).resolve().parents[1]
    evidence = json.loads((root / "docs/margins/evidence/local-qwen3-cache-2026-12-12.json").read_text("utf-8"))
    assert len(evidence["samples"]) == 48
    assert len(evidence["summary"]) == 4
    for row in evidence["samples"]:
        assert row["cached_input_tokens"] == (row["input_tokens"] - 1 if row["cache"] == "warm" else 0)
        assert row["input_tokens"] - row["cached_input_tokens"] == row["uncached_input_tokens"]
        assert row["cost_usd"] is None
    assert evidence["cave_audit"]["requests"] == evidence["cave_audit"]["unchanged_hashes"] == 18
    assert not evidence["cave_transform_verified"]
