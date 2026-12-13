---
name: airflow
description: 'Build Apache Airflow 3 DAGs with TaskFlow, explicit data intervals, and safe retries. Use for scheduled workflows and reproducible partition replays.'
category: data
tags: [airflow, orchestration, dag, pipelines, scheduling, etl, workflows]
models: [sonnet, opus, gpt-6, gemini-3, glm-5]
version: 1.1.0
created: 2026-09-29
updated: 2026-12-13
author: ssrjkk
---
# Apache Airflow

> Build one repeatable, data-interval-aware DAG with the Airflow 3 public API.

## Quick Start
Use Python 3.12 and Bash in a new, writable lab directory. Install into an isolated environment with Airflow's matching constraints. The exercise does not start a web server or require a cloud account.

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install "apache-airflow==3.4.1"   --constraint "https://raw.githubusercontent.com/apache/airflow/constraints-3.4.1/constraints-3.12.txt"
export AIRFLOW_HOME="$PWD/airflow-home"
export AIRFLOW__CORE__DAGS_FOLDER="$PWD/dags"
export AIRFLOW__CORE__LOAD_EXAMPLES=False
export AIRFLOW_LAB_OUTPUT="$PWD/output"
mkdir -p "$AIRFLOW__CORE__DAGS_FOLDER"
airflow db migrate
```

## When to Use
- Schedule an ETL job whose inputs and outputs depend on a named partition or interval.
- Coordinate tasks that can retry independently and give a reproducible answer after backfill.
- Observe task-level failure and ownership, rather than hiding failures in a monolithic job.
- Do not use a DAG as a low-latency event consumer or move large datasets through XCom.

## Best Practices

### Repeats and data intervals
- Derive output identity from `data_interval_start`, not from today's wall clock.
- Use explicit scheduling and set `catchup` deliberately. Catchup controls automatic past schedules; a requested backfill is a separate operation.
- For external sinks use an idempotent write strategy or unique business key. Make overlapping runs safe or prohibit them.
- TaskFlow XCom should carry small metadata or a pointer, not the batch data.

### Failure and ownership
- Keep network calls and heavyweight initialization out of DAG parsing.
- Set task timeouts and retries based on known transient failures; retrying a permanent input error wastes resources.
- Test a task failure and the retry path in staging. Do not infer distributed behavior from the local scheduler-free exercise.

## Dependencies
The example uses Airflow 3.4.1 and Python 3.12. Use the official constraint file for the exact Airflow and Python pair. On Windows, use WSL; the exercise assumes a POSIX filesystem and Bash.

```bash
airflow version
```

## Examples
Save this block as `dags/daily_orders.py` in the initialized lab. It writes one small JSON result per interval to a local directory. The temporary file is on the same filesystem, allowing an atomic replacement. That is a local-lab technique, not a shared storage contract between distributed workers.

```python
import json
import os
from pathlib import Path
from tempfile import NamedTemporaryFile

import pendulum
from airflow.sdk import dag, get_current_context, task


@dag(start_date=pendulum.datetime(2026, 1, 1, tz="UTC"), schedule="@daily", catchup=False)
def daily_orders():
    @task
    def summarize() -> dict:
        start = get_current_context()["data_interval_start"]
        return {"interval": start.date().isoformat(), "count": 2, "total_cents": 275}

    @task
    def publish(summary: dict) -> None:
        destination = Path(os.environ["AIRFLOW_LAB_OUTPUT"])
        destination.mkdir(parents=True, exist_ok=True)
        target = destination / (summary["interval"] + ".json")
        with NamedTemporaryFile(mode="w", encoding="utf-8", dir=destination, delete=False) as temp:
            json.dump(summary, temp, sort_keys=True)
        Path(temp.name).replace(target)

    publish(summarize())


daily_orders()
```

Run one scheduled interval twice:

```bash
airflow dags list-import-errors
airflow dags test daily_orders 2026-02-01T00:00:00+00:00
airflow dags test daily_orders 2026-02-01T00:00:00+00:00
ls "$AIRFLOW_LAB_OUTPUT"
cat "$AIRFLOW_LAB_OUTPUT"/*.json
```

The directory should contain exactly one result for the selected logical interval. It must have `count: 2` and `total_cents: 275`; the file's contents should remain identical on replay.

## Step-by-Step
1. Define the schedule, time zone, interval identity and output.
2. Build a top-level DAG with the public Airflow 3 SDK.
3. Connect tasks with TaskFlow and pass only the interval or summary through XCom.
4. Run a parse check and replay a known interval with `dags test`.
5. Verify that the same interval replaces the same result rather than appending another.
6. Before moving to production, test a worker/executor setup and choose a shared durable sink.

## Validation
- `airflow dags list-import-errors` reports no DAG import failure.
- The two runs succeed and create just one JSON file with 275 cents and two rows.
- A different logical interval has a different output identity.
- No web server or scheduler was started for this proof; it does not test backfill concurrency, remote storage or production alerts.

## Troubleshooting
- Missing DAG: verify `AIRFLOW_HOME`, `AIRFLOW__CORE__DAGS_FOLDER`, and the import-error list.
- Wrong interval or duplicated output: review time zone, schedule type, and the business key used by the sink.
- SQLite and local files are for this lab. Do not copy them into a multi-worker production setup.
- [Airflow quick start](https://airflow.apache.org/docs/apache-airflow/stable/start.html), [public Airflow 3 interface](https://airflow.apache.org/docs/apache-airflow/stable/public-airflow-interface.html), [best practices](https://airflow.apache.org/docs/apache-airflow/stable/best-practices.html).
