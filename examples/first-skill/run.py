"""Offline checkout demo by ssrjkk; uses the same synthetic case as Academy."""
from __future__ import annotations

import argparse
import json
from pathlib import Path


def corrected_shipping(subtotal: int) -> int:
    return 0 if subtotal >= 3000 else 299


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--variant", choices=("both", "observed", "fixed"), default="both")
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[2]
    fixture = json.loads((root / "academy" / "qa.json").read_text(encoding="utf-8"))["fixture"]

    observed = [
        (row["subtotal"], row["expected_shipping"], row["actual_shipping"])
        for row in fixture if row["actual_shipping"] != row["expected_shipping"]
    ]
    fixed = [
        (row["subtotal"], row["expected_shipping"], corrected_shipping(row["subtotal"]))
        for row in fixture if corrected_shipping(row["subtotal"]) != row["expected_shipping"]
    ]
    if args.variant in ("both", "observed"):
        for subtotal, expected, actual in observed:
            print(f"Before: {subtotal} RUB subtotal -> {actual} RUB shipping (expected {expected} RUB)")
        print(f"Before: {len(fixture) - len(observed)}/{len(fixture)} checks passed")
    if args.variant in ("both", "fixed"):
        print(f"After:  {len(fixture) - len(fixed)}/{len(fixture)} checks passed")
    if args.variant == "observed":
        return int(bool(observed))
    if args.variant == "fixed":
        return int(bool(fixed))
    return int(not observed or bool(fixed))


if __name__ == "__main__":
    raise SystemExit(main())
