"""Caller-side request planning. No interception, network, or command execution."""
from __future__ import annotations

import hashlib
import json
from collections.abc import Mapping, Sequence
from dataclasses import dataclass, replace
from enum import Enum

from .metrics import Gate, Observation, benefit


class Mode(str, Enum):
    ADAPTIVE = "adaptive"
    ECO = "eco"
    BALANCED = "balanced"
    DEEP = "deep"
    AUDIT = "audit"
    OFF = "off"


@dataclass(frozen=True)
class Capabilities:
    model: str
    client: str
    native_compaction: bool = False
    native_reasoning: bool = True
    reasoning_levels: tuple[str, ...] = ()
    effort_mutable_without_cache_change: bool = False


@dataclass(frozen=True)
class Block:
    text: str
    kind: str = "message"
    foldable: bool = False
    exit_code: int | None = None


@dataclass(frozen=True)
class Plan:
    blocks: tuple[Block, ...]
    originals: Mapping[int, Block]
    reasoning_recommendation: str | None
    effort_override: str | None
    communication: str | None
    gate: Gate
    context_pressure: bool | None


def _fold(text: str, allowed_lines: frozenset[str]) -> str:
    # Only exact caller-attested boilerplate is eligible. Never scan away arbitrary logs.
    lines = text.splitlines(keepends=True)
    folded = []
    i = 0
    while i < len(lines):
        end = i + 1
        if lines[i].rstrip("\r\n") in allowed_lines:
            while end < len(lines) and lines[i] == lines[end]:
                end += 1
        if end - i >= 3:
            ending = "\r\n" if lines[i].endswith("\r\n") else "\n"
            folded += [lines[i], f"[In the Margins: {end-i-1} identical lines omitted]{ending}"]
        else:
            folded.extend(lines[i:end])
        i = end
    candidate = "".join(folded)
    return candidate if len(candidate.encode()) < len(text.encode()) else text


def scope_key(
    c: Capabilities,
    workload: str,
    mode: Mode,
    safe_duplicate_lines: frozenset[str] = frozenset(),
    *,
    effort_transition: tuple[str, str] | None = None,
) -> str:
    """Isolate base-policy evidence from measurements of an exact reasoning change."""
    log_policy = hashlib.sha256(json.dumps(sorted(safe_duplicate_lines), ensure_ascii=False).encode()).hexdigest()
    parts: tuple[object, ...] = ("v1", c.model, c.client, workload, mode.value, log_policy, c.native_compaction,
             c.native_reasoning, c.reasoning_levels, c.effort_mutable_without_cache_change)
    if effort_transition is not None:
        before, after = effort_transition
        if before == after or not all(level in c.reasoning_levels for level in (before, after)):
            raise ValueError("effort transition must contain distinct supported levels")
        parts = (*parts, "effort-transition-v1", effort_transition)
    return hashlib.sha256(json.dumps(parts, ensure_ascii=False).encode()).hexdigest()


def plan(
    blocks: Sequence[Block],
    capabilities: Capabilities,
    *,
    pinned_prefix: int,
    workload: str,
    mode: Mode = Mode.ADAPTIVE,
    complexity: str = "normal",
    observations: Sequence[Observation] = (),
    safe_duplicate_lines: frozenset[str] = frozenset(),
    calibrate: bool = False,
    allow_auto_effort: bool = False,
    current_effort: str | None = None,
    context_tokens: int | None = None,
    context_budget: int | None = None,
    locale: str = "en",
) -> Plan:
    """Preserve stable request prefix. The host owns native messages, tools, and cache."""
    if not 0 <= pinned_prefix <= len(blocks):
        raise ValueError("invalid pinned prefix length")
    if not workload or locale not in {"en", "ru"}:
        raise ValueError("workload and locale must be explicit")
    if complexity not in {"simple", "normal", "critical"}:
        raise ValueError("invalid complexity")
    if (context_tokens is not None and context_tokens < 0) or (context_budget is not None and context_budget <= 0):
        raise ValueError("invalid context accounting")
    pressure = context_tokens >= context_budget if context_tokens is not None and context_budget is not None else None
    original = tuple(blocks)
    if mode == Mode.OFF:
        return Plan(original, {}, None, None, None, Gate(False, "off", 0), None)
    gate = benefit(scope_key(capabilities, workload, mode, safe_duplicate_lines), observations)
    if calibrate and gate.reason == "insufficient-comparable-runs":
        gate = Gate(True, "explicit-calibration", gate.count)
    if mode in {Mode.DEEP, Mode.AUDIT} or complexity == "critical":
        gate = Gate(False, "quality-first", gate.count)
    elif capabilities.native_compaction:
        gate = Gate(False, "native-compaction", gate.count)

    recommend = "high" if mode in {Mode.DEEP, Mode.AUDIT} or complexity == "critical" else (
        "low" if complexity == "simple" and (mode == Mode.ECO or (mode == Mode.ADAPTIVE and not pressure)) else "medium")
    levels = capabilities.reasoning_levels
    override = None
    if (allow_auto_effort and not capabilities.native_reasoning and capabilities.effort_mutable_without_cache_change
            and current_effort is not None and current_effort in levels and recommend in levels
            and current_effort != recommend and gate.enabled and not calibrate):
        effort_scope = scope_key(capabilities, workload, mode, safe_duplicate_lines,
                                 effort_transition=(current_effort, recommend))
        if benefit(effort_scope, observations).enabled:
            override = recommend
    out = list(original)
    originals: dict[int, Block] = {}
    if gate.enabled and safe_duplicate_lines:
        for i in range(pinned_prefix, len(out)):
            block = out[i]
            if block.kind != "log" or not block.foldable or block.exit_code != 0:
                continue
            folded = _fold(block.text, safe_duplicate_lines)
            if folded != block.text:
                out[i] = replace(block, text=folded)
                originals[i] = block
    communication = None
    if gate.enabled and (mode == Mode.ECO or (mode == Mode.ADAPTIVE and (pressure or complexity == "simple"))):
        communication = ("Пиши естественно и по делу. Сохраняй выводы, оговорки и результаты проверок."
                         if locale == "ru" else
                         "Write naturally and directly. Keep conclusions, caveats, and verification results.")
    return Plan(tuple(out), originals, recommend, override, communication, gate, pressure)
