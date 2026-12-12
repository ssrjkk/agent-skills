#!/usr/bin/env python3
"""Run an offline comparison of leaked and valid held-out ML evaluation."""

from __future__ import annotations

import argparse
import hashlib
import json
import random
import sys
from collections import Counter
from collections.abc import Iterable, Sequence
from dataclasses import dataclass
from pathlib import Path

LAB_VERSION = 1
DATASET_SEED = 2301
TEST_ROWS_PER_CLASS = 10
FEATURE_AVAILABLE_AT_DISPATCH = {"queue_busy": True, "closure_flag": False}


@dataclass(frozen=True)
class Shipment:
    row_id: int
    queue_busy: int
    closure_flag: int
    late: int


def make_data() -> list[Shipment]:
    rng = random.Random(DATASET_SEED)
    rows = []
    for row_id in range(80):
        late = row_id % 2
        # A busy queue is an imperfect signal; closure_flag exists after delivery.
        queue_busy = late if rng.random() < 0.72 else 1 - late
        rows.append(Shipment(row_id, queue_busy, late, late))
    return rows


def split(rows: Sequence[Shipment], seed: int) -> tuple[list[Shipment], list[Shipment]]:
    """Stratify the split; labels are used only to allocate rows, not as features."""
    rng = random.Random(seed)
    train, test = [], []
    for label in (0, 1):
        group = [row for row in rows if row.late == label]
        rng.shuffle(group)
        test.extend(group[:TEST_ROWS_PER_CLASS])
        train.extend(group[TEST_ROWS_PER_CLASS:])
    return train, test


def majority(labels: Iterable[int]) -> int:
    counts = Counter(labels)
    # Deterministic fallback and tie resolution, based on training only.
    return int(counts[1] > counts[0])


def signal(row: Shipment, feature: str) -> int:
    if feature == "queue_busy":
        return row.queue_busy
    if feature == "closure_flag":
        return row.closure_flag
    raise ValueError(f"Unknown feature: {feature}")


def fit(train: Sequence[Shipment], feature: str) -> dict[int, int]:
    fallback = majority(row.late for row in train)
    model = {}
    for value in (0, 1):
        examples = [row.late for row in train if signal(row, feature) == value]
        model[value] = majority(examples) if examples else fallback
    return model


def metrics(actual: Sequence[int], predicted: Sequence[int]) -> dict[str, int | float]:
    if not actual or len(actual) != len(predicted):
        raise ValueError("Expected equal, nonempty label and prediction sequences")
    confusion = Counter(zip(actual, predicted, strict=True))
    tp, fp = confusion[(1, 1)], confusion[(0, 1)]
    tn, fn = confusion[(0, 0)], confusion[(1, 0)]
    return {
        "accuracy": (tp + tn) / len(actual),
        "precision": tp / (tp + fp) if tp + fp else 0.0,
        "recall": tp / (tp + fn) if tp + fn else 0.0,
        "f1": 2 * tp / (2 * tp + fp + fn) if 2 * tp + fp + fn else 0.0,
        "true_positive": tp,
        "false_positive": fp,
        "true_negative": tn,
        "false_negative": fn,
    }


def scenario(
    train: Sequence[Shipment],
    test: Sequence[Shipment],
    feature: str,
) -> dict[str, object]:
    model = fit(train, feature)
    result = metrics([row.late for row in test], [model[signal(row, feature)] for row in test])
    return {
        "feature": feature,
        "available_at_dispatch": FEATURE_AVAILABLE_AT_DISPATCH[feature],
        "metrics": result,
    }


def evaluate(seed: int) -> dict[str, object]:
    train, test = split(make_data(), seed)
    test_ids = ",".join(str(row.row_id) for row in sorted(test, key=lambda row: row.row_id))
    return {
        "schema": 1,
        "lab": "ml-evaluation-leakage",
        "version": LAB_VERSION,
        "scope": "local_synthetic_exercise",
        "dataset_seed": DATASET_SEED,
        "split_seed": seed,
        "train_count": len(train),
        "test_count": len(test),
        "test_ids_sha256": hashlib.sha256(test_ids.encode("ascii")).hexdigest(),
        "leaked_demo": scenario(train, test, "closure_flag"),
        "valid_demo": scenario(train, test, "queue_busy"),
        "majority_baseline": metrics([row.late for row in test], [majority(row.late for row in train)] * len(test)),
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seed", type=int, default=7, help="Train/test split seed (default: 7).")
    parser.add_argument("--evidence", type=Path, help="Create a local JSON file; never overwrite.")
    args = parser.parse_args(argv)
    payload = json.dumps(evaluate(args.seed), indent=2) + "\n"
    if args.evidence is not None:
        try:
            with args.evidence.open("x", encoding="utf-8") as handle:
                handle.write(payload)
        except OSError as exc:
            print(f"Could not create evidence file: {exc}", file=sys.stderr)
            return 2
    sys.stdout.write(payload)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
