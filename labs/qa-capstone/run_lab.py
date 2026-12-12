#!/usr/bin/env python3
"""Run local contract checks and optionally save a structured evidence record."""

from __future__ import annotations

import argparse
import json
import sys
import unittest
from pathlib import Path

from contract_checks import make_suite
from order_lifecycle import FIXTURES, LAB_VERSION


class RecordedResult(unittest.TextTestResult):
    """Keep stable check names and outcomes, without traceback or local paths."""

    def __init__(self, stream, descriptions: bool, verbosity: int) -> None:
        super().__init__(stream, descriptions, verbosity)
        self.checks: list[dict[str, str]] = []

    def stopTest(self, test: unittest.TestCase) -> None:  # noqa: N802 - unittest callback
        # Children of a failing subtest have the same test case id prefix.
        kinds = (
            ("error", self.errors),
            ("fail", self.failures),
            ("skip", self.skipped),
            ("fail", self.unexpectedSuccesses),
            ("expected_failure", self.expectedFailures),
        )
        check_id = test.id()
        status = "pass"
        for name, entries in kinds:
            tests = (entry[0] if isinstance(entry, tuple) else entry for entry in entries)
            if any(case.id() == check_id or case.id().startswith(check_id + " ") for case in tests):
                status = name
                break
        self.checks.append({"id": check_id.rsplit(".", 1)[-1], "status": status})
        super().stopTest(test)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--fixture", required=True, choices=tuple(FIXTURES))
    parser.add_argument("--evidence", type=Path, help="Create a new local JSON file; never overwrite.")
    args = parser.parse_args(argv)
    result = unittest.TextTestRunner(verbosity=2, resultclass=RecordedResult).run(
        make_suite(FIXTURES[args.fixture])
    )
    if not isinstance(result, RecordedResult):
        raise RuntimeError("Unexpected unittest result")
    passed = bool(result.checks) and result.wasSuccessful() and all(
        check["status"] == "pass" for check in result.checks
    )
    evidence = {
        "schema": 1,
        "lab": "qa-order-lifecycle",
        "version": LAB_VERSION,
        "fixture": args.fixture,
        "scope": "local_synthetic_exercise",
        "passed": passed,
        "checks": result.checks,
    }
    if args.evidence is not None:
        try:
            with args.evidence.open("x", encoding="utf-8") as handle:
                json.dump(evidence, handle, indent=2)
                handle.write("\n")
        except OSError as exc:
            print(f"Could not create evidence file: {exc}", file=sys.stderr)
            return 2
        print(f"Saved local evidence: {args.evidence}")
    return 0 if passed else 1


if __name__ == "__main__":
    raise SystemExit(main())
