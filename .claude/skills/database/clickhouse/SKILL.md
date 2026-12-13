---
name: clickhouse
description: "Use ClickHouse for read-heavy OLAP over large append-oriented fact tables. Do not substitute it for a transactional ledger or request-time row updates."
category: database
tags: [clickhouse, olap, columnar, analytics, aggregations, partitioning]
models: [sonnet, opus, gpt-6, gemini-3, glm-5]
created: 2026-09-29
author: ssrjkk
version: 1.1.0
updated: 2026-12-13
---
# ClickHouse

## Quick Start

Run from this skill directory in a fresh workspace with **ClickHouse Local** installed. Choose a new state path for each run. No service, credentials, or published ports are needed.

```bash
clickhouse local --path ./clickhouse-exercise --multiquery < examples/events.sql
```

Alternative using the embedded chDB engine, without a server:

```bash
python -m pip install 'chdb==4.5.1'
python examples/run_embedded.py
```

## When to Use

Use ClickHouse for read-heavy OLAP over large append-oriented fact tables. Do not substitute it for a transactional ledger or request-time row updates.

## Step-by-Step

1. Start with `MergeTree`. Its sorting key clusters related rows; a ClickHouse primary key is a sparse index, not a uniqueness constraint. Put commonly filtered columns early, and check the resulting granule pruning.

2. Begin without partitions unless lifecycle operations require them. Monthly partitions can suit time-based retention if they remain large enough; do not partition by customer or another high-cardinality key by default.

3. Batch inserts to avoid excessive small parts. Use explicit UTC timestamps and integers for cents or counters; benchmark `LowCardinality` on repeated labels before applying it broadly.

4. Choose exact versus approximate deliberately: `uniqExact` trades memory for exactness, while `uniq` is approximate. If using `argMax`, resolve equal timestamps with a stable tie-breaker rather than relying on merge order.

5. Treat TTL and ReplacingMergeTree deduplication as merge-driven, not immediate guarantees. Avoid deploying retention or engine changes without a rollback plan and a restore rehearsal.

## Examples

[Runnable fixture](./examples/events.sql) · [Embedded chDB runner](./examples/run_embedded.py)

The fixture also includes this plan inspection:

```sql
EXPLAIN indexes = 1
SELECT sum(units) FROM skill_events WHERE account_id = 1;
```

## Validation

The fixture asserts two account-1 events totaling five. `EXPLAIN` prints index/granule information; these three rows are not a performance benchmark.

Embedded verification used chDB 4.5.1 (ClickHouse engine 26.11.1.1). It is not a server acceptance test: check replication, auth, backup and distributed execution separately.

## Troubleshooting

If reads remain high, inspect `read_rows`, `read_bytes`, and memory in server query logs at representative volume. If parts grow faster than merges, inspect insertion batch size and partition cardinality first.

## Sources

- [MergeTree](https://clickhouse.com/docs/reference/engines/table-engines/mergetree-family/mergetree)
- [ClickHouse Local](https://clickhouse.com/docs/operations/utilities/clickhouse-local)
