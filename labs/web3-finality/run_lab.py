#!/usr/bin/env python3
"""Inspect a local chain fixture and check a learner's receipt classifications."""

from __future__ import annotations

import argparse
import json
import sys
from collections.abc import Iterable
from pathlib import Path

FIXTURE = Path(__file__).with_name("snapshots.json")
STATUSES = {"observed", "orphaned", "confirmed", "wrong_chain"}


def load_json(path: Path) -> object:
    """Reject ambiguous learner answers instead of silently keeping the last key."""
    def unique(pairs: Iterable[tuple[str, object]]) -> dict[str, object]:
        data: dict[str, object] = {}
        for key, value in pairs:
            if key in data:
                raise ValueError(f"Duplicate JSON key: {key}")
            data[key] = value
        return data

    def invalid_constant(value: str) -> object:
        raise ValueError(f"Not a JSON value: {value}")

    return json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=unique, parse_constant=invalid_constant)


def classify(snapshot: dict, expected_chain: str, required: int) -> dict[str, str | int | None]:
    receipt = snapshot["receipt"]
    if snapshot["chain_id"] != expected_chain or receipt["chain_id"] != expected_chain:
        return {"status": "wrong_chain", "depth": None}
    height = receipt["height"]
    if type(height) is not int or type(snapshot["head"]) is not int or not 0 <= height <= snapshot["head"]:
        raise ValueError("Invalid receipt or head height in local fixture")
    canonical_hash = snapshot["canonical"].get(str(height))
    if not canonical_hash:
        raise ValueError("Fixture does not identify the canonical block at the receipt height")
    if canonical_hash != receipt["block_hash"]:
        return {"status": "orphaned", "depth": 0}
    depth = snapshot["head"] - height + 1
    return {"status": "confirmed" if depth >= required else "observed", "depth": depth}


def compare(fixture: dict, answers: object) -> dict[str, object]:
    snapshots = fixture["snapshots"]
    ids = {snapshot["id"] for snapshot in snapshots}
    if not isinstance(answers, dict) or answers.keys() != ids:
        raise ValueError("Supply exactly one answer for each snapshot ID listed in the template")
    checks = []
    for snapshot in snapshots:
        snapshot_id = snapshot["id"]
        answer = answers[snapshot_id]
        if not isinstance(answer, dict) or answer.keys() != {"status", "depth"}:
            raise ValueError(f"{snapshot_id}: an answer needs status and depth")
        status, depth = answer["status"], answer["depth"]
        if not isinstance(status, str) or status not in STATUSES:
            raise ValueError(f"{snapshot_id}: choose a status listed in the README")
        if depth is not None and (type(depth) is not int or depth < 0):
            raise ValueError(f"{snapshot_id}: depth must be a nonnegative integer or null")
        if (status == "wrong_chain") != (depth is None):
            raise ValueError(f"{snapshot_id}: only wrong_chain uses null depth")
        expected = classify(snapshot, fixture["expected_chain_id"], fixture["required_confirmations"])
        checks.append({
            "id": snapshot_id,
            "submitted": {"status": status, "depth": depth},
            "passed": answer == expected,
        })
    return {
        "schema": 1,
        "lab": "web3-receipt-finality",
        "fixture": fixture["fixture"],
        "scope": "local_synthetic_exercise",
        "required_confirmations": fixture["required_confirmations"],
        "passed": all(check["passed"] for check in checks),
        "checks": checks,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--answers", type=Path, help="Check a completed local answer JSON file")
    parser.add_argument("--evidence", type=Path, help="Create a new evidence JSON file; never overwrite")
    args = parser.parse_args(argv)
    if args.evidence is not None and args.answers is None:
        parser.error("--evidence requires --answers")
    try:
        fixture = load_json(FIXTURE)
        if not isinstance(fixture, dict):
            raise ValueError("Expected a JSON object for the local fixture")
        report = fixture if args.answers is None else compare(fixture, load_json(args.answers))
        payload = json.dumps(report, indent=2) + "\n"
        if args.evidence is not None:
            with args.evidence.open("x", encoding="utf-8") as handle:
                handle.write(payload)
    except (KeyError, OSError, ValueError) as exc:
        print(f"Cannot run the local exercise: {exc}", file=sys.stderr)
        return 2
    sys.stdout.write(payload)
    return 0 if args.answers is None or report["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
