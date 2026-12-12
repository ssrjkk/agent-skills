"""Two deterministic implementations of the same synthetic order contract."""

from collections.abc import Callable
from dataclasses import dataclass

LAB_VERSION = 1
INITIAL_STATUS = "pending"
Action = Callable[["Order", str], bool]

_NORMAL_TRANSITIONS = {
    ("pending", "pay"): "paid",
    ("paid", "ship"): "shipped",
    ("pending", "cancel"): "canceled",
    ("paid", "cancel"): "canceled",
}


@dataclass
class Order:
    status: str = INITIAL_STATUS


def correct(order: Order, action: str) -> bool:
    """Apply an allowed action; rejected actions must leave the status unchanged."""
    next_status = _NORMAL_TRANSITIONS.get((order.status, action))
    if next_status is None:
        return False
    order.status = next_status
    return True


def regression(order: Order, action: str) -> bool:
    """An ordinary regression incorrectly permits cancellation after shipment."""
    if order.status == "shipped" and action == "cancel":
        order.status = "canceled"
        return True
    return correct(order, action)


FIXTURES: dict[str, Action] = {"correct": correct, "regression": regression}
