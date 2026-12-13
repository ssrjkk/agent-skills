---
name: apache-spark
description: 'Build and verify Apache Spark DataFrame transformations. Includes a runnable local PySpark fixture for joins, grain, and query plans.'
category: data
tags: [apache-spark, spark, big-data, dataframe, etl, pyspark, distributed]
models: [sonnet, opus, gpt-6, gemini-3, glm-5]
version: 1.1.0
created: 2026-09-29
updated: 2026-12-13
author: ssrjkk
---
# Apache Spark

> Prove the grain and totals of a Spark job locally before moving it to a cluster.

## Quick Start
Use Python 3.12 and a working Java 21, then install the tested PySpark version in an isolated environment. Run from a writable directory. The sample uses two local Spark worker threads and does not need a distributed filesystem.

```bash
java -version
python -m venv .venv
source .venv/bin/activate
python -m pip install "pyspark==4.3.0"
```

Use the version-matched installation instructions if another Python, Java or Spark version is required. For containers, size the heap for the available memory; do not copy cluster limits into this lab.

## When to Use
- Process data that requires parallel or distributed scanning, joins or aggregation.
- Review data grain or correctness of a job before increasing its resources.
- Compare a physical plan and runtime metrics on a representative workload.
- Prefer a simpler local query engine when the workload fits it; Spark scheduling has an overhead.

## Best Practices

### Correctness first
- Give inputs an explicit schema and state the expected grain before every join. Inspect unmatched keys instead of silently dropping them.
- Preaggregate one-to-many facts to the target grain before combining separate totals.
- Use explicit time zones, decimal or integer units for currency, and stable test data.
- Make known-small results observable. Do not use `collect()` on unbounded data.

### Measurement and operation
- Inspect the plan with `explain("formatted")`, then look at measured scans, shuffle, skew and spills.
- A broadcast hint replicates data; confirm it fits executor memory. Cache only when the same intermediate is reused and release it afterward.
- Fix skew and partition counts based on measured task variability, not a universal partition count.
- In streaming, configure checkpoints, output mode and sink semantics explicitly. This batch test establishes none of those guarantees.

## Dependencies
The tested environment uses PySpark 4.3.0 with Java 21 and Python 3.12. No pandas or separate metastore is needed. In a headless environment where Spark cannot resolve the machine name, bind only the local driver to loopback.

```bash
export SPARK_LOCAL_IP=127.0.0.1
```

## Examples
Save the Python block as `totals.py`. Two payment rows and two shipment rows belong to the same order; joining the raw facts first would double both totals. The second order has no payments and must remain visible.

```python
from pyspark.sql import SparkSession, functions as F

spark = (
    SparkSession.builder.master("local[2]")
    .appName("order-grain")
    .config("spark.ui.enabled", "false")
    .config("spark.sql.shuffle.partitions", "2")
    .getOrCreate()
)
try:
    orders = spark.createDataFrame([("A",), ("B",)], "order_id string")
    payments = spark.createDataFrame(
        [("A", 100), ("A", 50)], "order_id string, cents long"
    )
    shipments = spark.createDataFrame(
        [("A", "S1"), ("A", "S2")], "order_id string, shipment_id string"
    )
    paid = payments.groupBy("order_id").agg(F.sum("cents").alias("paid_cents"))
    sent = shipments.groupBy("order_id").agg(F.count("*").alias("shipments"))
    result = orders.join(paid, "order_id", "left").join(sent, "order_id", "left")
    result = result.fillna({"paid_cents": 0, "shipments": 0}).orderBy("order_id")
    result.explain("formatted")
    rows = [tuple(row) for row in result.collect()]  # bounded two-row fixture
    assert rows == [("A", 150, 2), ("B", 0, 0)], rows
    print(rows)
finally:
    spark.stop()
```

```bash
python totals.py
```

Expected: order A has 150 payment cents and two shipments; order B remains with zero for both. The comments in the physical plan are not a benchmark result.

## Step-by-Step
1. Identify the output row grain and business key of each source.
2. Make a small fixture with a missing relationship and a many-to-many join risk.
3. Compare expected numbers by hand before running Spark.
4. Aggregate the independent facts and join only the reduced results.
5. Record the formatted plan and resource metrics when tuning on real data.
6. Keep the fixture in a regression suite through any tuning.

## Validation
- The sample exits after asserting exactly two ordered rows and stops the Spark session.
- Missing relationships do not remove the second order.
- Money totals use integer cents and are not inflated by independent child rows.
- Local results do not prove real cluster sizing or streaming correctness.

## Troubleshooting
- Java gateway errors: check the compatible JDK, `JAVA_HOME` and local host resolution.
- A correct but slow job: compare plan and runtime metrics before applying hints.
- [PySpark installation](https://spark.apache.org/docs/latest/api/python/getting_started/install.html), [Spark SQL tuning](https://spark.apache.org/docs/latest/sql-performance-tuning.html).
