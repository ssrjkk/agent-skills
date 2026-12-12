"""Measured, local-only benefit decisions. No text or secrets required."""
from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass
from math import isfinite


@dataclass(frozen=True)
class Measure:
    input_tokens: int
    output_tokens: int
    cached_tokens: int
    elapsed_ms: float
    tool_calls: int
    passed: bool
    quality: float
    cost: float | None = None

    def __post_init__(self) -> None:
        if (any(type(n) is not int or n < 0 for n in (self.input_tokens, self.output_tokens, self.cached_tokens, self.tool_calls))
                or self.cached_tokens > self.input_tokens or type(self.passed) is not bool
                or not isfinite(self.elapsed_ms) or self.elapsed_ms < 0
                or not isfinite(self.quality) or not 0 <= self.quality <= 1
                or (self.cost is not None and (not isfinite(self.cost) or self.cost < 0))):
            raise ValueError("invalid usage measurement")


@dataclass(frozen=True)
class Observation:
    """Comparable pair. Run totals already include any model-based optimization overhead."""

    scope: str
    baseline: Measure
    optimized: Measure


@dataclass(frozen=True)
class Gate:
    enabled: bool
    reason: str
    count: int


def benefit(scope: str, observations: Sequence[Observation]) -> Gate:
    """Latest 8 matching pairs; fail closed on regressions or insufficient evidence."""
    pairs = [p for p in observations if p.scope == scope][-8:]
    n = len(pairs)
    if any(not p.optimized.passed or p.optimized.quality < p.baseline.quality
           or p.optimized.cached_tokens < p.baseline.cached_tokens for p in pairs):
        return Gate(False, "quality-test-or-cache-regression", n)
    if n < 3 or any(not p.baseline.passed for p in pairs):
        return Gate(False, "insufficient-comparable-runs", n)
    priced = all(p.baseline.cost is not None and p.optimized.cost is not None for p in pairs)
    unpriced = all(p.baseline.cost is None and p.optimized.cost is None for p in pairs)
    if not priced and not unpriced:
        return Gate(False, "inconsistent-cost-data", n)

    def spend(m: Measure) -> float:
        if priced:
            assert m.cost is not None
            return m.cost
        return m.input_tokens - m.cached_tokens + m.output_tokens

    old = sum(spend(p.baseline) for p in pairs)
    new = sum(spend(p.optimized) for p in pairs)
    old_time = sum(p.baseline.elapsed_ms for p in pairs)
    new_time = sum(p.optimized.elapsed_ms for p in pairs)
    if old <= 0 or new > 0.95 * old or new_time > 1.05 * old_time:
        return Gate(False, "no-net-benefit", n)
    return Gate(True, "measured-benefit", n)
