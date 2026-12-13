---
name: dbt
description: 'Build and test SQL transformations with dbt. Includes an offline DuckDB walkthrough for incremental updates, seed tests, and rerun validation.'
category: data
tags: [dbt, analytics, data-engineering, models, sql, testing, warehouse]
models: [sonnet, opus, gpt-6, gemini-3, glm-5]
version: 1.1.0
created: 2026-09-29
updated: 2026-12-13
author: ssrjkk
---
# dbt Analytics Engineering

> Turn raw rows into explicitly tested relations, with a runnable local project.

## Quick Start
Use Python 3.12 for the example and a new working directory. The exercise uses DuckDB, so it needs neither a server nor warehouse credentials. Run the shell blocks in Bash; on Windows, use WSL or create the listed files and run dbt from that directory.

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install "dbt-core==1.12.8" "dbt-duckdb==1.11.1" "duckdb==2.0.1"
```

## When to Use
- Build warehouse transformations as versioned SQL, with clear dependencies and tests.
- Create a mart with one defined row grain and explicit business keys.
- Validate a repeatable build on an isolated target before promotion.
- Use a separate ingestion or orchestration tool when the task is not SQL transformation.

## Best Practices

### Define the contract before materialization
- Start with an ordinary table or view. Write the row grain and choose which fields can change.
- Use `ref()` for dbt-managed dependencies and `source()` for declared upstream relations outside the dbt project.
- Add uniqueness and not-null tests on the key, then test important business constraints. Tests detect invalid data; they do not sanitize it.
- Integer cents avoid floating-point reconciliation errors in this exercise.

### Make retries testable
- Adapter strategies differ: pick one that supports updates and test its key behavior on the target engine.
- Deduplicate the input before incremental mutation or reject bad keys explicitly. Use an update policy consistent with the source system.
- Specify late arrivals and deletions separately. A watermark on event time can miss older events; hard deletes need a declared policy.
- Keep tokens and warehouse connection data out of committed profiles. This local project needs no credentials.

## Dependencies
Install only the adapter for your target. The offline example uses dbt Core 1.x with `dbt-duckdb`; it is not an instruction to install the BigQuery or PostgreSQL adapter as well. Verify the adapter and dbt versions, then check the profile before reporting an environment issue.

```bash
dbt --version
```

## Examples
Create a new `orders-lab` directory. The sample re-reads every seed row on purpose to demonstrate an incremental update by key, not to benchmark warehouse efficiency.

```bash
mkdir orders-lab && cd orders-lab || exit 1
mkdir models seeds
cat > dbt_project.yml <<'YAML'
name: orders_lab
version: '1.0.0'
config-version: 2
profile: orders_lab
model-paths: ["models"]
seed-paths: ["seeds"]
YAML
cat > profiles.yml <<'YAML'
orders_lab:
  target: dev
  outputs:
    dev:
      type: duckdb
      path: ./orders.duckdb
      schema: main
      threads: 1
YAML
cat > seeds/orders.csv <<'CSV'
order_id,amount_cents
A,150
B,125
CSV
cat > models/fct_orders.sql <<'SQL'
{{ config(materialized='incremental', unique_key='order_id', incremental_strategy='delete+insert') }}
select order_id, amount_cents from {{ ref('orders') }}
SQL
cat > models/sources_and_tests.yml <<'YAML'
version: 2
seeds:
  - name: orders
    columns:
      - name: order_id
        data_tests: [not_null, unique]
models:
  - name: fct_orders
    columns:
      - name: order_id
        data_tests: [not_null, unique]
      - name: amount_cents
        data_tests: [not_null]
YAML
```

Build twice with the same input:

```bash
export DBT_SEND_ANONYMOUS_USAGE_STATS=false
dbt build --profiles-dir . && dbt build --profiles-dir . || exit 1
python - <<'PYTHON'
import duckdb
with duckdb.connect("orders.duckdb", read_only=True) as con:
    print(con.execute("select count(*), sum(amount_cents) from main.fct_orders").fetchone())
PYTHON
```

A total of 275 cents across two rows should remain 275. To rehearse a late update, change A's value from 150 to 200 in the seed, run `dbt build --profiles-dir .` again, then repeat the inspection. There should still be two orders and the total should be 325. An incremental build here does not remove records deleted from the seed.

## Step-by-Step
1. Set the required grain, the key and the currency unit.
2. Create a local profile and a seed containing deliberately small, inspectable data.
3. Implement the model, then add schema and business tests.
4. Compare the first and second output on identical inputs.
5. Update one input and prove that the existing key changes without duplication.
6. Decide on timestamp, deletion and warehouse cost policies before production.

## Validation
- `dbt build` runs the seed, model and tests; the example needs no credentials.
- Identical input reruns leave two rows and 275 cents. Updating A leaves two rows and changes the total to 325.
- A missing key or duplicate row is rejected by tests in the seed before downstream build.
- If you change adapters, verify the strategy and schema before reusing conclusions.
- This example checks correctness on a fixture, not warehouse-scale performance.

## Troubleshooting
- Missing profile: run inside `orders-lab` with `--profiles-dir .`.
- Duplicates or an unexpected total: check the seed tests, the declared grain and the incremental adapter strategy.
- Removed rows still present: define a deletion strategy or use a controlled full refresh on an isolated target.
- Sources: [dbt seeds](https://docs.getdbt.com/docs/build/seeds), [incremental models](https://docs.getdbt.com/docs/build/incremental-models), [DuckDB adapter](https://github.com/duckdb/dbt-duckdb).
