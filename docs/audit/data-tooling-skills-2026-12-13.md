# Data skills: first runs and replay

Reviewed December 13, 2026 UTC in English and Russian. Both old quick
starts depended on unconfigured tooling, and the examples did not show
what a second run should do. The replacements start from disposable lab
directories and specify a testable result.

## dbt

The old project did not declare the source schema used by its SQL, mixed
two unrelated adapters, and had no usable profile. The replacement builds
a seed, tests the input key, runs an incremental model using a local
DuckDB profile, and inspects the resulting relation.

Using Python 3.12, dbt Core 1.12.8, dbt-duckdb 1.11.1 and DuckDB 2.0.1:
both languages rebuilt the same two rows at 275 cents. A late update
changed the total to 325 without adding a duplicate. A duplicate key in
the input failed the seed test. The incremental demo scans the whole
seed by design and does not infer production warehouse efficiency, late
event handling for other adapters or hard-delete behavior.
[dbt seeds](https://docs.getdbt.com/docs/build/seeds),
[incremental models](https://docs.getdbt.com/docs/build/incremental-models),
[DuckDB adapter](https://github.com/duckdb/dbt-duckdb).

## Airflow

The old quick start launched standalone services before giving the
learner a runnable DAG, used incomplete snippets, and mixed scheduled
catchup and requested backfills. The replacement pins Airflow and Python
constraints, uses the Airflow 3 public SDK, and explicitly derives the
output identity from the run's data interval. Local files and SQLite
are not a distributed storage or production worker configuration.
On Python 3.12 with Airflow 3.4.1, the test migrated a new SQLite
metadata store and replayed the same interval twice from each language.
There was one byte-identical JSON output with two orders and 275 cents.
No scheduler or multi-worker deployment was exercised.
[Airflow 3 quick start](https://airflow.apache.org/docs/apache-airflow/stable/start.html),
[public interface](https://airflow.apache.org/docs/apache-airflow/stable/public-airflow-interface.html),
[best practices](https://airflow.apache.org/docs/apache-airflow/stable/best-practices.html).

## Reproduce from the actual skill text

Use separate environments as specified by each skill and set
`DBT_SKILL_BIN` and `AIRFLOW_SKILL_BIN` to their bin directories, then
run `python -m pytest -q tests/test_data_tooling_skill_examples.py`.
No warehouse, cloud account, external scheduler or user data is needed.
