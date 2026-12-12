#!/usr/bin/env python3
"""Run visible local reconciliation checks and optionally save their outcomes."""

from __future__ import annotations

import argparse
import json
import sys
from copy import deepcopy
from pathlib import Path

import checks


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--evidence", type=Path, help="Create a local JSON report; do not overwrite.")
    args = parser.parse_args(argv)
    fixture_path = Path(__file__).with_name("fixtures.json")
    with fixture_path.open(encoding="utf-8") as handle:
        fixture: checks.Fixtures = json.load(handle)
    results: list[dict[str, str]] = []
    for name, check in sorted(vars(checks).items()):
        if not name.startswith("test_") or not callable(check):
            continue
        try:
            check(deepcopy(fixture))
        except AssertionError as exc:
            status = "fail"
            print(f"{name}: {exc}", file=sys.stderr)
        except Exception as exc:  # Each local check is separately reported.
            status = "error"
            print(f"{name}: {type(exc).__name__}: {exc}", file=sys.stderr)
        else:
            status = "pass"
        results.append({"id": name, "status": status})

    passed = bool(results) and all(result["status"] == "pass" for result in results)
    report = {
        "schema": 1,
        "lab": "web3-event-reconciliation",
        "fixture": fixture["fixture"],
        "scope": "local_synthetic_exercise",
        "passed": passed,
        "checks": results,
    }
    payload = json.dumps(report, indent=2) + "\n"
    if args.evidence is not None:
        try:
            with args.evidence.open("x", encoding="utf-8") as handle:
                handle.write(payload)
        except OSError as exc:
            print(f"Could not create evidence: {exc}", file=sys.stderr)
            return 2
    sys.stdout.write(payload)
    return 0 if passed else 1


if __name__ == "__main__":
    raise SystemExit(main())
