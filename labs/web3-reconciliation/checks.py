"""Visible acceptance checks; add your own test_* functions here."""

from collections.abc import Callable
from copy import deepcopy
from typing import TypedDict

from reconcile import Event, reconcile


class Snapshot(TypedDict):
    canonical: dict[str, str]
    events: list[Event]


class Fixtures(TypedDict):
    schema: int
    fixture: str
    before_fork: Snapshot
    after_fork: Snapshot


Check = Callable[[Fixtures], None]


def totals(snapshot: Snapshot) -> dict[str, int]:
    return reconcile(snapshot["canonical"], snapshot["events"])


def test_initial_tally(fixtures: Fixtures) -> None:
    expected = {"demo-blue": 6}
    if totals(fixtures["before_fork"]) != expected:
        raise AssertionError("Initial snapshot should contain 6 demo-blue credits.")


def test_canonical_tally(fixtures: Fixtures) -> None:
    expected = {"demo-blue": 11, "demo-gold": 2}
    if totals(fixtures["after_fork"]) != expected:
        raise AssertionError("After the fork, expected 11 demo-blue and 2 demo-gold credits.")


def test_repeat_and_order_do_not_change_tally(fixtures: Fixtures) -> None:
    source = fixtures["after_fork"]
    reversed_and_repeated: Snapshot = {
        "canonical": source["canonical"],
        "events": list(reversed(source["events"])) + source["events"],
    }
    if totals(reversed_and_repeated) != totals(source):
        raise AssertionError("Replayed and reordered rows must not change totals.")


def test_conflicting_canonical_id_is_rejected(fixtures: Fixtures) -> None:
    broken = deepcopy(fixtures["after_fork"])
    conflicting = deepcopy(broken["events"][0])
    conflicting["delta"] += 1
    broken["events"].append(conflicting)
    try:
        totals(broken)
    except ValueError:
        return
    raise AssertionError("One canonical ID with two different payloads must be rejected.")


# Add at least one new test_* function. The runner discovers it automatically.
# Useful boundary case: reuse a logical ID on an orphan branch and the chosen
# branch. The canonical row wins; the orphan row must not consume the ID.
