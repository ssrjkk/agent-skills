---
name: pandas
description: "Validate joins and compute exact tabular totals without multiplying rows in pandas."
category: data
tags: [pandas, python, data-analysis, dataframe, etl, csv, time-series]
models: [sonnet, opus, gpt-6, gemini-3, glm-5]
version: 1.1.0
created: 2026-09-20
updated: 2026-12-13
author: ssrjkk
---
# pandas

Build a customer report that preserves each row and computes exact integer-cent totals. Use this exercise as a small starting point for tabular joins, not as a benchmark for all dataframe operations.

## Quick Start

In a virtual environment, install pandas and save the next block as `customer_report.py`.

```bash
python -m pip install "pandas>=2.2,<4"
python customer_report.py
```

## When to Use

- Combine in-memory tables with an explicit key and an expected row count.
- Group line items or events before merging independent fact tables.
- Use a database or partitioned pipeline when input size or integer ranges exceed the assumptions of this small exercise.

## Examples

Ada has orders of 1200 and 800 cents and refunds of 300 and 200 cents, giving 1500 net. Lin has 500 net. Sam has no activity but stays in the report with zeroes.

```python
import pandas as pd
from pandas.api.types import is_integer_dtype

KEY = "customer_id"


def totals(facts: pd.DataFrame, customers: pd.DataFrame, label: str) -> pd.DataFrame:
    if facts[KEY].isna().any() or not facts[KEY].isin(customers[KEY]).all():
        raise ValueError("fact without a known customer")
    cents = facts["amount_cents"]
    if not is_integer_dtype(cents) or cents.isna().any() or (cents < 0).any():
        raise ValueError("amount_cents must contain nonnegative integer cents")
    return (
        facts.groupby(KEY, as_index=False)["amount_cents"]
        .sum()
        .rename(columns={"amount_cents": label})
        .astype({label: "Int64"})
    )


def customer_report(customers: pd.DataFrame, orders: pd.DataFrame, refunds: pd.DataFrame) -> pd.DataFrame:
    if customers[KEY].isna().any():
        raise ValueError("missing customer ID")
    sales = totals(orders, customers, "gross_cents")
    credits = totals(refunds, customers, "refunded_cents")
    out = customers.merge(sales, on=KEY, how="left", validate="one_to_one")
    out = out.merge(credits, on=KEY, how="left", validate="one_to_one")
    money = ["gross_cents", "refunded_cents"]
    out[money] = out[money].fillna(0)
    out["net_cents"] = out["gross_cents"] - out["refunded_cents"]
    return out.sort_values(KEY, ignore_index=True)


def fixture() -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    people = pd.DataFrame({KEY: [1, 2, 3], "name": ["Ada", "Lin", "Sam"]})
    orders = pd.DataFrame({KEY: [1, 1, 2], "amount_cents": [1200, 800, 500]})
    refunds = pd.DataFrame({KEY: [1, 1], "amount_cents": [300, 200]})
    return people, orders, refunds


if __name__ == "__main__":
    result = customer_report(*fixture())
    assert result["net_cents"].tolist() == [1500, 500, 0]
    print(result.to_string(index=False))
```

## Step-by-Step

1. Specify the key on both sides and agree on its dtype before loading joins from real data. Leading zeros in external identifiers may be meaningful; don't blindly coerce them to numbers.
2. Reject missing customer keys according to the intended rule. Unlike SQL equality, pandas merge can match null keys to each other.
3. Aggregate each independent fact table first. Use `validate="one_to_one"` when merging grouped totals with customers so a duplicate dimension ID raises instead of inflating totals.
4. Fill only the missing aggregate columns. Do not treat unknown or invalid input prices as zero. The nullable integer dtype preserves cents through the left join within signed 64-bit limits.
5. Check total rows, missing-row behavior, and totals against independent controls. Benchmark indexes or categorical dtype on representative data before assuming either saves time.

## Validation

Run the command and confirm net values `1500, 500, 0`. Duplicate a customer row and rerun: merge validation should raise rather than double-count. A null or unknown fact key must also raise. In production, check amount bounds before summing and decide how to handle refunds without orders rather than silently dropping them.

## References

- [pandas merge: null keys and cardinality checks](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.merge.html)
- [pandas nullable integer dtype](https://pandas.pydata.org/docs/user_guide/integer_na.html)
- [Equivalent SQLite practice](https://ssrjkk.github.io/agent-skills/skills/sql-querying.html)
