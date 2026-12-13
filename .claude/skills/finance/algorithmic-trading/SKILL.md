---
name: algorithmic-trading
description: "Build algorithmic trading systems: backtesting, strategy design, order execution, risk management, and market data pipelines. Use for quantitative finance."
category: finance
tags: [algorithmic-trading, backtesting, strategy, quantitative, finance, market-data, execution, risk]
models: [sonnet, opus, gpt-6, gemini-3, glm-5]
version: "1.1.0"
created: 2026-09-29
updated: 2026-12-13
author: ssrjkk
---
# Algorithmic Trading: Simulation First

Use this skill to check bookkeeping and timing in a toy simulator with invented prices. No broker API, symbols, investment recommendations, orders, accounts, or live mode are included.

## Quick Start

Run the two Python 3.10+ files below in a new directory. Prices, cash and fees are in integer cents. The fixture uses one artificial instrument, one unit at most, and binary target positions: flat or long.

## When to Use

- Audit whether a strategy's backtest uses information available at decision time and whether the reported balance reconciles.
- Keep synthetic development fixtures separate from any later evaluation datasets. A profitable simulated path is not evidence of a profitable system or an execution guarantee.

## Step-by-Step

1. Declare when a feature, decision and execution become available. In this discrete toy simulator, a decision after event `t` is acted on at event `t+1`.
2. Ignore the final target if there is no later event; value existing inventory at the final simulation price. This mark is not realized cash.
3. Count fees on every executed fill. Skip unaffordable entries; the cash balance must not become negative.
4. Define a realistic independent test set before changing parameters. A real-world evaluation would need point-in-time data and explicit assumptions for market hours, costs, liquidity, delays and unmatched orders.

## Examples

Save as `backtest.py`, then `check_backtest.py`. The fill price is a defined input to the simulation, not a claim about tradable prices.

```python
# backtest.py
from dataclasses import dataclass


@dataclass(frozen=True)
class Result:
    cash: int
    units: int
    equity: int
    fills: tuple[tuple[int, int], ...]


def simulate(prices: list[int], targets: list[int], cash: int, fee: int) -> Result:
    if not prices or len(prices) != len(targets) or min(prices) <= 0:
        raise ValueError("need aligned positive prices")
    if cash < 0 or fee < 0 or any(target not in (0, 1) for target in targets):
        raise ValueError("invalid cash, fee, or position target")
    units = 0
    fills = []
    for index, price in enumerate(prices[1:], start=1):
        change = targets[index - 1] - units
        if change == 0:
            continue
        updated = cash - change * price - fee
        if updated < 0:
            continue
        cash, units = updated, units + change
        fills.append((index, change))
    return Result(cash, units, cash + units * prices[-1], tuple(fills))
```

```python
# check_backtest.py
from backtest import Result, simulate

assert simulate([100, 120, 150], [1, 0, 1], 200, 2) == Result(
    cash=226, units=0, equity=226, fills=((1, 1), (2, -1)),
)
assert simulate([100, 120], [1, 0], 121, 2) == Result(121, 0, 121, ())
assert simulate([100, 120, 150], [1, 1, 0], 200, 2) == Result(78, 1, 228, ((1, 1),))
assert simulate([100], [1], 200, 2) == Result(200, 0, 200, ())
```

## Validation

- Run `python check_backtest.py`. The checks verify next-event execution, fees, insufficient cash, end-of-series behavior, and separation of equity from realized cash.
- The fixture has no slippage, book depth, latency, borrowing, corporate actions or market data. It establishes only local timing and arithmetic.
- If publishing hypothetical performance in a regulated context, get a qualified review of the applicable rules; a disclaimer is not a substitute.

## Troubleshooting

- Return is larger after adding costs: compare identical fills and investigate whether fees change which orders are affordable.
- Results depend on the last signal: inspect the event indexing and check that no price is used before its event.
- Model hypothesis changes after seeing the holdout: track the new hypothesis and evaluate on untouched data.

## References

- [SEC: Investment Adviser Marketing; hypothetical performance context](https://www.sec.gov/resources-small-businesses/small-business-compliance-guides/investment-adviser-marketing)
