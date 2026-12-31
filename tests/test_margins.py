"""Local contracts, including lossless access to omitted output."""
from __future__ import annotations

import json
from dataclasses import replace
from types import MappingProxyType
from typing import Any

import pytest
from click.testing import CliRunner

from claude_skills.cli import cli
from claude_skills.margins import (
    Block,
    Capabilities,
    Checkpoint,
    LocalState,
    Measure,
    Mode,
    Observation,
    Plan,
    SkillSpec,
    ToolCall,
    ToolHistory,
    advise_context,
    benefit,
    load_skills,
    plan,
    scope_key,
)

CAPS = Capabilities("example-model", "example-client")
LINE = "background heartbeat received"
LOG = Block((LINE + "\r\n") * 30 + "test: 10 passed\n", "log", True, 0)
KEYWORDS = frozenset({LINE})


def example(c: Capabilities = CAPS, **kwargs: Any) -> Plan:
    return plan([LOG, LOG], c, pinned_prefix=1, workload="suite",
                safe_duplicate_lines=KEYWORDS, **kwargs)


def pair(scope: str = "run", **kwargs: Any) -> Observation:
    base = Measure(1000, 100, 300, 1200, 4, True, 1.0, 0.01)
    improved = Measure(800, 90, 300, 1150, 3, True, 1.0, 0.008)
    return Observation(scope, base, replace(improved, **kwargs))


def test_no_change_before_calibration_and_full_off():
    assert not example().gate.enabled
    assert example().blocks == (LOG, LOG)
    assert example(mode=Mode.OFF, calibrate=True).reasoning_recommendation is None


def test_exact_prefix_and_recoverable_suffix():
    r = example(calibrate=True, context_budget=10, context_tokens=10, locale="ru")
    assert r.blocks[0] is LOG
    assert r.originals[1] is LOG
    assert "29 identical" in r.blocks[1].text
    assert "test: 10 passed" in r.blocks[1].text
    assert r.context_pressure is True
    assert r.communication is not None and r.communication.startswith("Пиши")


@pytest.mark.parametrize("block", [Block(LOG.text), replace(LOG, exit_code=1), replace(LOG, foldable=False)])
def test_unattested_output_not_folded(block):
    r = plan([block], CAPS, pinned_prefix=0, workload="ci", calibrate=True, safe_duplicate_lines=KEYWORDS)
    assert r.blocks == (block,)
    assert r.originals == {}


@pytest.mark.parametrize("mode", [Mode.DEEP, Mode.AUDIT, Mode.OFF])
def test_quality_modes_never_fold(mode):
    assert example(mode=mode, calibrate=True).blocks == (LOG, LOG)


def test_capability_and_critical_fallback():
    assert not example(replace(CAPS, native_compaction=True), calibrate=True).gate.enabled
    assert example(complexity="critical", calibrate=True).reasoning_recommendation == "high"
    assert not example(complexity="critical", calibrate=True).gate.enabled


@pytest.mark.parametrize("change", [{"quality": 0.99}, {"passed": False}, {"cached_tokens": 299},
                                    {"elapsed_ms": 1300}, {"cost": 0.0101}])
def test_failed_benefit_policies(change):
    assert not benefit("run", [pair(**change)] * 3).enabled


def test_isolated_measured_policy_and_effort():
    c = replace(CAPS, native_reasoning=False, reasoning_levels=("low", "medium"),
                effort_mutable_without_cache_change=True)
    scope = scope_key(c, "suite", Mode.ADAPTIVE, KEYWORDS)
    rows = [pair(scope)] * 3
    def check(observations: list[Observation], **overrides: Any) -> Plan:
        args = {"complexity": "simple", "allow_auto_effort": True, "current_effort": "medium", **overrides}
        return example(c, observations=observations, **args)

    assert check(rows).reasoning_recommendation == "low"
    assert check(rows).effort_override is None
    low = scope_key(c, "suite", Mode.ADAPTIVE, KEYWORDS, effort_transition=("medium", "low"))
    reverse = scope_key(c, "suite", Mode.ADAPTIVE, KEYWORDS, effort_transition=("low", "medium"))
    assert len({scope, low, reverse}) == 3
    assert check([*rows, *([pair(low)] * 3)]).effort_override == "low"
    assert check([*rows, *([pair(reverse)] * 3)]).effort_override is None
    calibrated = [*rows, *([pair(low)] * 3)]
    assert check(calibrated, current_effort=None).effort_override is None
    assert check(calibrated, calibrate=True).effort_override is None
    assert check([*calibrated, pair(low, cached_tokens=299)]).effort_override is None
    assert check([pair(low)] * 3).effort_override is None
    assert check(calibrated, current_effort="low").effort_override is None
    assert check(calibrated, complexity="normal", current_effort="low").effort_override is None
    with pytest.raises(ValueError, match="distinct supported levels"):
        scope_key(c, "suite", Mode.ADAPTIVE, KEYWORDS, effort_transition=("unsupported", "low"))
    assert example(c, observations=rows).effort_override is None
    assert not example(CAPS, observations=rows).gate.enabled
    assert not example(c, mode=Mode.ECO, observations=rows).gate.enabled
    assert not example(c, observations=[*rows, pair(scope, passed=False)], calibrate=True).gate.enabled


def test_usage_validation_and_unpriced():
    with pytest.raises(ValueError):
        pair(cached_tokens=9999)
    with pytest.raises(ValueError):
        pair(elapsed_ms=float("nan"))
    row = pair(cost=None)
    assert not benefit("run", [row] * 3).enabled
    row = replace(row, baseline=replace(row.baseline, cost=None))
    assert benefit("run", [row] * 3).enabled


def test_tool_history_reference_and_loop_after_other_action():
    h = ToolHistory()
    read = ToolCall("read", {"b": 2, "a": 1}, "version 1", True, True)
    equivalent = replace(read, arguments={"a": 1, "b": 2})
    write = ToolCall("write", {}, "version 1")
    h.record(read, succeeded=True, result_reference="saved")
    h.record(write, succeeded=True, result_reference="must-not-reuse")
    assert h.advise(equivalent).previous_result == "saved"
    assert h.advise(write).action == "proceed"
    assert h.advise(replace(write, single_shot=True)).action == "confirm-repeat"
    assert h.advise(replace(read, state_key="version 2")).action == "proceed"
    h.record(read, succeeded=False)
    assert h.advise(read).action == "proceed"
    h.record(write, succeeded=False)
    h.record(read, succeeded=False)
    assert h.advise(read).action == "replan"



def test_tool_call_accepts_read_only_mappings():
    mutable = ToolCall("read", {"path": "README.md", "offset": 0}, "rev-1", True, True)
    immutable = replace(mutable, arguments=MappingProxyType({"offset": 0, "path": "README.md"}))
    assert immutable.fingerprint() == mutable.fingerprint()

    history = ToolHistory()
    history.record(immutable, succeeded=True, result_reference="saved")
    assert history.advise(mutable).previous_result == "saved"


def test_only_budgeted_local_skills(tmp_path):
    skill = tmp_path / "ai" / "review"
    skill.mkdir(parents=True)
    (skill / "SKILL.md").write_text("review text")
    spec = SkillSpec("review", "ai", ("review",))
    assert load_skills(tmp_path, "review", [spec], locale="ru")[0].locale == "en"
    assert not load_skills(tmp_path, "review", [spec], budget_bytes=3)
    assert not load_skills(tmp_path, "preview", [spec])
    with pytest.raises(ValueError):
        load_skills(tmp_path, "review", [replace(spec, name="../escape")])
    link = skill / "SKILL.ru.md"
    try:
        link.symlink_to(skill / "SKILL.md")
    except (OSError, NotImplementedError):
        return
    assert load_skills(tmp_path, "review", [spec], locale="ru")[0].locale == "en"


def test_state_roundtrip_scope_isolation_and_forget(tmp_path):
    cp = Checkpoint("goal", ("decision",), ("next",), ("file",))
    local = LocalState(tmp_path / "local")
    local.save("one", cp)
    for _ in range(35):
        local.record(pair())
    again = LocalState(tmp_path / "local")
    assert again.load("one") == cp
    assert again.load("two") is None
    assert len(again.observations("run")) == 32
    assert not again.observations("other")
    again.clear_observations("run")
    again.forget("one")
    assert not again.observations("run")
    assert again.load("one") is None


def test_context_keeps_whole_checkpoint_or_stops():
    cp = Checkpoint("goal", ("decision",), references=("evidence",))
    opts: dict[str, Any] = {"used_tokens": 120, "limit_tokens": 100, "reserved_tokens": 20, "approved_checkpoint": cp}
    assert advise_context(**opts, native_compaction=True).action == "native"
    assert advise_context(**opts, native_compaction=False, count_tokens=lambda _: 85).checkpoint is None
    resume = advise_context(**opts, native_compaction=False, count_tokens=lambda _: 42)
    assert resume.action == "review-new-session"
    assert resume.checkpoint is not None and "evidence" in resume.checkpoint
    assert advise_context(used_tokens=9, limit_tokens=10, reserved_tokens=1, native_compaction=False).action == "keep"


def test_cli_registered_and_machine_readable(tmp_path):
    run = CliRunner()
    request = {"capabilities": {"model": "a", "client": "b"}, "blocks": [{"text": "abc"}],
               "workload": "fixture", "pinned_prefix": 1}
    result = run.invoke(cli, ["margins", "plan", "-"], input=json.dumps(request))
    assert result.exit_code == 0, result.output
    assert json.loads(result.output)["blocks"][0]["text"] == "abc"
    assert run.invoke(cli, ["margins", "plan", "-"], input="[]").exit_code == 1
    state = str(tmp_path / "local")
    assert run.invoke(cli, ["margins", "checkpoint", state, "s", "--write", "-"],
                      input='{"goal":"keep"}').exit_code == 0
    assert "keep" in run.invoke(cli, ["margins", "checkpoint", state, "s"]).output
    assert run.invoke(cli, ["margins", "checkpoint", state, "s", "--forget"]).exit_code == 0


def test_cli_measure_then_disable_on_quality_regression(tmp_path):
    from dataclasses import asdict

    runner = CliRunner()
    state = str(tmp_path / "local")
    request = {
        "capabilities": asdict(CAPS), "workload": "suite", "mode": "adaptive",
        "pinned_prefix": 1, "blocks": [asdict(LOG), asdict(LOG)],
        "safe_duplicate_lines": [LINE],
    }

    def plan_with_state() -> dict[str, Any]:
        r = runner.invoke(cli, ["margins", "plan", "-", "--state", state], input=json.dumps(request))
        assert r.exit_code == 0, r.output
        data: dict[str, Any] = json.loads(r.output)
        return data

    first = plan_with_state()
    assert not first["gate"]["enabled"]
    scope = first["scope"]
    for _ in range(3):
        record = runner.invoke(cli, ["margins", "record", state, "-"], input=json.dumps(asdict(pair(scope))))
        assert record.exit_code == 0, record.output
    active = plan_with_state()
    assert active["gate"]["enabled"]
    assert active["blocks"][0]["text"] == LOG.text
    assert active["originals"]["1"]["text"] == LOG.text
    stats = runner.invoke(cli, ["margins", "stats", state, scope])
    assert len(json.loads(stats.output)["pairs"]) == 3
    assert runner.invoke(cli, ["margins", "record", state, "-"], input=json.dumps(
        asdict(pair(scope, quality=0.25)))).exit_code == 0
    reverted = plan_with_state()
    assert not reverted["gate"]["enabled"]
    assert reverted["blocks"] == [asdict(LOG), asdict(LOG)]
