"""Select a review threshold on validation data, then evaluate the frozen choice."""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).parent
THRESHOLDS = (40, 50, 60, 70, 80)
BASELINE = 70
MAX_REVIEWS = 5
MISS_COST = 4
FALSE_ALERT_COST = 1


def read_rows(path: Path) -> tuple[list[tuple[str, int, int]], str]:
    raw = path.read_bytes()
    source = csv.DictReader(raw.decode("utf-8").splitlines())
    if source.fieldnames != ["id", "score", "label"]:
        raise ValueError("Spreadsheet columns must be id, score, label")
    rows = []
    ids = set()
    for row in source:
        row_id = row["id"]
        if None in row or not row_id or row_id in ids or not row["score"] or row["label"] not in ("0", "1"):
            raise ValueError("Invalid or duplicate fixture row")
        score = int(row["score"])
        if not 0 <= score <= 100:
            raise ValueError("Score must be between 0 and 100")
        ids.add(row_id)
        rows.append((row_id, score, int(row["label"])))
    if len(rows) != 10 or len({r[2] for r in rows}) != 2:
        raise ValueError("Expected ten rows and both classes")
    return rows, hashlib.sha256(raw).hexdigest()


def evaluate(rows: list[tuple[str, int, int]], threshold: int) -> dict[str, int]:
    tp = fp = tn = fn = 0
    for _, score, label in rows:
        predicted = score >= threshold
        if predicted and label:
            tp += 1
        elif predicted:
            fp += 1
        elif label:
            fn += 1
        else:
            tn += 1
    return {
        "threshold": threshold, "true_positive": tp, "false_positive": fp,
        "true_negative": tn, "false_negative": fn, "reviews": tp + fp,
        "cost": MISS_COST * fn + FALSE_ALERT_COST * fp,
    }


def validation() -> tuple[list[tuple[str, int, int]], str, list[dict[str, int]]]:
    rows, digest = read_rows(HERE / "validation.csv")
    return rows, digest, [evaluate(rows, t) for t in THRESHOLDS]


def choose_threshold(candidates: list[dict[str, int]]) -> int:
    """Select minimum cost within capacity; ties choose the higher threshold."""
    feasible = [row for row in candidates if row["reviews"] <= MAX_REVIEWS]
    if not feasible:
        raise ValueError("No threshold fits the validation review budget")
    return min(feasible, key=lambda row: (row["cost"], -row["threshold"]))["threshold"]


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--threshold", type=int, choices=THRESHOLDS,
                        help="Threshold chosen on validation only")
    parser.add_argument("--evidence", type=Path, help="Write a new JSON report without overwriting")
    args = parser.parse_args()
    if (args.threshold is None) != (args.evidence is None):
        parser.error("--threshold and --evidence must be supplied together")
    try:
        val, val_hash, candidates = validation()
        if args.threshold is None:
            print(json.dumps({"max_reviews": MAX_REVIEWS, "miss_cost": MISS_COST,
                              "false_alert_cost": FALSE_ALERT_COST, "validation": candidates}, indent=2))
            return 0
        if args.threshold != choose_threshold(candidates):
            raise ValueError("Choice is not optimal under the validation rules; holdout was not opened")
        test, test_hash = read_rows(HERE / "holdout.csv")
        if {r[0] for r in test} & {r[0] for r in val}:
            raise ValueError("Validation and holdout IDs overlap")
        chosen = evaluate(test, args.threshold)
        report = {
            "schema": 1, "lab": "ml-decision-threshold", "version": 1, "scope": "local_synthetic_exercise",
            "validation_sha256": val_hash, "holdout_sha256": test_hash,
            "validation_results": candidates, "chosen_threshold": args.threshold,
            "review_budget": MAX_REVIEWS, "holdout": chosen, "baseline": evaluate(test, BASELINE),
            "holdout_budget_met": chosen["reviews"] <= MAX_REVIEWS,
            "recommendation": "review_required" if chosen["reviews"] > MAX_REVIEWS else "within_fixture_budget",
        }
        payload = json.dumps(report, indent=2) + "\n"
        with args.evidence.open("x", encoding="utf-8") as out:
            out.write(payload)
        print(payload, end="")
        return 0
    except (OSError, ValueError) as error:
        parser.exit(2, f"{error}\n")


if __name__ == "__main__":
    raise SystemExit(main())
