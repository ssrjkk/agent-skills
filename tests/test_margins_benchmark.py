"""Test the In the Margins benchmark protocol without network, models or credentials."""

from __future__ import annotations

import json
import sys

import pytest

from tests.load_scripts import load_script

PIN = "c5fea1e0b4f1a619f1c92f0ca5faa78d746bff97"
CASES = [{"id": "unit", "prompt": "Normalize tag names", "rubric": "Correctness, completeness", "test_suite": "tests@sha256:test"}]


def test_fixture_all_four_arms_both_cache_states(tmp_path):
    tool = load_script("margins_benchmark.py")
    cases_file = tmp_path / "cases.json"
    output = tmp_path / "report.json"
    cases_file.write_text(json.dumps(CASES), encoding="utf-8")
    argv = [
        "--cases", str(cases_file), "--output", str(output), "--model", "fixture-model", "--client", "fixture-client",
        "--repeats", "3", "--seed", "81", "--caveman-commit", PIN, "--fixture",
    ]
    assert tool.main(argv) == 0
    report = json.loads(output.read_text(encoding="utf-8"))
    assert report["data_kind"] == "synthetic_protocol_fixture"
    assert report["caveman_commit"] == PIN
    assert "Normalize tag names" not in output.read_text(encoding="utf-8")
    assert len(report["rows"]) == 24
    assert {r["arm"] for r in report["rows"]} == {"baseline", "concise", "caveman", "margins"}
    assert {r["cache_state"] for r in report["rows"]} == {"cold", "warm"}
    assert report["summary"]["warm"]["margins"]["metrics"]["cost_usd"] == {"n": 0, "median": None}
    assert report["summary"]["warm"]["margins"]["net_benefit_observed"] is None
    assert report["summary"]["cold"]["margins"]["metrics"]["cached_input_tokens"]["median"] == 0
    with pytest.raises(SystemExit, match="2"):
        tool.main(argv)


def test_runner_executes_without_shell_in_isolated_workdir(tmp_path):
    tool = load_script("margins_benchmark.py")
    runner = tmp_path / "runner.py"
    runner.write_text(
        '''
import json
import pathlib
import sys

req = json.load(sys.stdin)
assert not list(pathlib.Path.cwd().iterdir())
pathlib.Path("marker").write_text("one arm")
assert req["prompt"] == "Normalize tag names"
assert bool(req["concise_instruction"]) == (req["arm"] == "concise")
print(json.dumps(dict(
    req,
    usage_source="synthetic",
    elapsed_ms=12.5,
    metrics={},
)))
''',
        encoding="utf-8",
    )
    req = {
        "prompt": CASES[0]["prompt"],
        "arm": "concise",
        "concise_instruction": "Be concise without omitting necessary details.",
    }
    r1, elapsed1 = tool._external([sys.executable, str(runner)], req, 5)
    r2, elapsed2 = tool._external([sys.executable, str(runner)], req, 5)
    assert elapsed1 > 0 and elapsed2 > 0
    assert r1 == r2
    assert r1["usage_source"] == "synthetic"
    with pytest.raises(ValueError, match="usage_source=provider"):
        tool.validate(r1, req, True)
    assert not (tmp_path / "marker").exists()


def test_validation_rejects_unpinned_mismatch_bad_values_and_unverified_cache():
    tool = load_script("margins_benchmark.py")
    req = {
        "arm": "caveman", "cache_state": "cold", "model": "example", "client": "1.0",
        "case_id": "unit", "trial": 0, "seed": 11, "caveman_commit": PIN,
    }
    r = tool._fixture(req)
    assert tool.validate(r, req, False)["elapsed_ms"] == 52
    r["caveman_commit"] = "e" * 40
    with pytest.raises(ValueError, match="exact requested upstream commit"):
        tool.validate(r, req, False)
    r["caveman_commit"] = PIN
    r["metrics"]["input_tokens"] = True
    with pytest.raises(ValueError, match="invalid metric"):
        tool.validate(r, req, False)
    r = tool._fixture(req)
    r["metrics"]["cached_input_tokens"] = 200
    with pytest.raises(ValueError, match="cache subsets"):
        tool.validate(r, req, False)
    r = tool._fixture(req)
    r["usage_source"] = "provider"
    with pytest.raises(ValueError, match="verify cold/warm"):
        tool.validate(r, req, True)
    r["cache_state_verified"] = True
    r["trial"] += 1
    with pytest.raises(ValueError, match="does not match"):
        tool.validate(r, req, True)


def test_summary_requires_paired_quality_and_complete_metrics():
    tool = load_script("margins_benchmark.py")
    report = tool.benchmark(CASES, "test", model="example", client="1.0", caveman_commit=PIN, runner=None, repeats=1)
    rows = [r for r in report["rows"] if r["cache_state"] == "cold"]
    lean = next(r for r in rows if r["arm"] == "margins")
    lean["metrics"]["elapsed_ms"] = 10
    assert tool.summarize(rows, True)["margins"]["net_benefit_observed"] is True
    lean["metrics"]["quality"] = 0.5
    r = tool.summarize(rows, True)["margins"]
    assert r["paired_quality_or_test_regressions"] == 1
    assert r["net_benefit_observed"] is False
    lean["metrics"]["tests_total"] += 1
    with pytest.raises(ValueError, match="same number of tests"):
        tool.summarize(rows, True)
