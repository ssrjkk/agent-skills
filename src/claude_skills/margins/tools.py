"""Advisory deduplication; never executes, authorizes or retries tools."""
from __future__ import annotations

import hashlib
import json
from collections import deque
from collections.abc import Mapping
from dataclasses import dataclass


@dataclass(frozen=True)
class ToolCall:
    name: str
    arguments: Mapping[str, object]
    state_key: str
    read_only: bool = False
    cacheable: bool = False
    single_shot: bool = False

    def fingerprint(self) -> str:
        if not self.state_key:
            raise ValueError("tool state key must be explicit")
        # json.dumps handles dicts, not arbitrary Mapping implementations.
        # Normalize the public Mapping input while preserving the JSON-value
        # contract, deterministic ordering and rejection of invalid values.
        stable = json.dumps([self.name, dict(self.arguments), self.state_key],
                            sort_keys=True, separators=(",", ":"), allow_nan=False)
        return hashlib.sha256(stable.encode()).hexdigest()


@dataclass(frozen=True)
class Advice:
    action: str
    previous_result: str | None = None


class ToolHistory:
    """One caller-owned session. New state keys invalidate previous observations."""

    def __init__(self, *, window: int = 32, max_failures: int = 2) -> None:
        if window < 2 or not 2 <= max_failures <= window:
            raise ValueError("invalid loop limits")
        self._records: deque[tuple[str, bool, str | None]] = deque(maxlen=window)
        self._max_failures = max_failures

    def record(self, call: ToolCall, *, succeeded: bool, result_reference: str | None = None) -> None:
        reference = result_reference if succeeded and call.read_only and call.cacheable else None
        self._records.append((call.fingerprint(), succeeded, reference))

    def advise(self, call: ToolCall) -> Advice:
        key = call.fingerprint()
        failures = 0
        for prior, passed, reference in reversed(self._records):
            if prior != key:
                continue
            if passed:
                if call.single_shot and not call.read_only:
                    return Advice("confirm-repeat")
                if failures == 0 and call.read_only and call.cacheable and reference is not None:
                    return Advice("reuse", reference)
                break
            failures += 1
        if failures >= self._max_failures:
            return Advice("replan")
        return Advice("proceed")
