"""Learner starter: replace the naïve tally using the documented contract."""

from collections.abc import Mapping, Sequence
from typing import TypedDict


class Event(TypedDict):
    id: str
    height: int
    block_hash: str
    account: str
    delta: int


def reconcile(canonical: Mapping[str, str], events: Sequence[Event]) -> dict[str, int]:
    """Return account totals for this complete snapshot, without mutating inputs."""
    # This starter deliberately ignores the selected chain and repeat delivery.
    # Implement canonical filtering, idempotence, and conflict detection here.
    del canonical
    totals: dict[str, int] = {}
    for event in events:
        account = event["account"]
        totals[account] = totals.get(account, 0) + event["delta"]
    return totals
