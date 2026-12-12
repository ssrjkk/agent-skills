"""Check the local pilot contract without running a model in unit tests."""
from __future__ import annotations

import json
import statistics
from pathlib import Path
from typing import Any

import pytest

from tests.load_scripts import load_script

pilot = load_script("margins_local_pilot.py")


def test_endpoint_is_loopback_only() -> None:
    assert pilot.local_endpoint("http://127.0.0.1:8080") == "http://127.0.0.1:8080/completion"
    assert pilot.local_endpoint("http://[::1]:8080/") == "http://[::1]:8080/completion"
    for raw in (
        "https://127.0.0.1:8080", "http://localhost:8080", "http://example.com:8080",
        "http://127.0.0.1:8080/query?x=2", "http://user@127.0.0.1:8080",
        "http://127.0.0.1:8080/#x", "http://127.0.0.1",
    ):
        with pytest.raises(ValueError):
            pilot.local_endpoint(raw)


def test_calibration_preserves_pinned_rules_and_protected_failure() -> None:
    baseline = pilot.request_payload("baseline", "test", 1, pilot.CASES[0])
    margins = pilot.request_payload("margins-calibration", "test", 1, pilot.CASES[0])
    assert baseline["prompt"].split("<|im_end|>")[0] == margins["prompt"].split("<|im_end|>")[0]
    assert baseline["prompt"].count(pilot.BOILERPLATE) == 40
    assert margins["prompt"].count(pilot.BOILERPLATE) == 1
    assert "FAILURE unitTotal reason=timeout" in margins["prompt"]
    assert margins["cache_prompt"] is False and margins["seed"] == baseline["seed"]


def test_matched_pilot_keeps_failed_samples_and_unknown_telemetry() -> None:
    def fake(item: dict[str, Any]) -> dict[str, Any]:
        failed = "unitTotal" if "B-7" in item["prompt"] else "wrong"
        return {"content": json.dumps({"case": "B-7", "failed": failed, "reason": "timeout"}),
                "tokens_evaluated": 90, "tokens_predicted": 11}

    summary = pilot.run_pilot("test model", "test client", 2, 7, fake)
    assert len(summary["samples"]) == 18
    assert all(v["samples"] == 6 and 0 < v["tests_passed"] < v["tests_total"] for v in summary["summary"].values())
    assert all(r["cached_input_tokens"] is None and r["cost_usd"] is None for r in summary["samples"])
    assert summary["cache_verified"] is False
    with pytest.raises(ValueError):
        pilot.evaluate({"content": "{}"}, pilot.CASES[0])


def test_committed_pilot_evidence_reconciles_to_raw_samples() -> None:
    root = Path(__file__).resolve().parents[1]
    report = json.loads((root / "docs/margins/evidence/local-qwen3-0.6b-2026-12-12.json").read_text("utf-8"))
    assert report["cache_verified"] is False
    assert len(report["samples"]) == 27
    for arm, aggregate in report["summary"].items():
        rows = [r for r in report["samples"] if r["arm"] == arm]
        assert len(rows) == aggregate["samples"] == 9
        assert aggregate["median_input_tokens"] == statistics.median(r["input_tokens"] for r in rows)
        assert aggregate["tests_passed"] == sum(r["tests_passed"] for r in rows)
        assert aggregate["tests_total"] == sum(r["tests_total"] for r in rows) == 36
        assert all(r["cost_usd"] is None and r["cached_input_tokens"] is None for r in rows)
