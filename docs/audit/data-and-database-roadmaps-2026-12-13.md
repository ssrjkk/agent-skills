# Data engineering and databases: curriculum and runbook review

Reviewed December 13, 2026 UTC. Read both languages of the five-stage
[Data Engineering route](../roadmaps/data.html) and five-stage
[Database route](../roadmaps/database.html), plus the Russian-only
[Guide 10](../guides/10_Database_and_Stateful_Runbooks.html) and
[Guide 19](../guides/19_Data_Streaming_Kafka_ClickHouse_and_Lakehouse_Map.html).
A Russian scope note is not an English translation of either guide.

| Material | Concrete findings and exit criteria |
| --- | --- |
| Data Engineering, stages 1–5 | Keep SQL grain stable across joins; distinguish Arrow and Parquet. Decide Kafka retention and replay rules before deploying a cluster. Prove a retry and backfill give stable keys and totals. Compare Spark plans and measure spill before adding hints. For ClickHouse, reconcile the analytical output against dirty and replayed source records; do not equate a Kafka Engine materialized view with exactly-once external effects. |
| Databases, stages 1–5 | `EXPLAIN ANALYZE` executes the statement; SQLite WAL still has one writer. A three-replica Kubernetes topology is not proof of zero loss or ten-second recovery. `lock_timeout` is not a maximum lock-hold duration or a zero-downtime guarantee. Test cache-full writes and incremental scans. ClickHouse primary ordering keys do not establish uniqueness; evaluate ANN search against an exact baseline. |
| Guide 10 | Replaced an incomplete join on lock table and database IDs with PostgreSQL's actual blocker lookup. Removed instructions to terminate a session as an automatic step. Replaced fixed connection ratios and version-sensitive prepared-statement advice with checks against the driver's protocol and the PgBouncer feature table. Split restore, failover, memory and lag diagnosis. SQL was checked against documented interfaces, not executed against production or a two-session PostgreSQL cluster. |
| Guide 19 | Corrected the Kafka 3.8/4.0 ZooKeeper claim. Removed fixed NVMe retention, ClickHouse batch sizes, claims of product displacement and zero-copy as a storage default. Documented replay, invalid records and sink identity; added a concrete expected result. |

Primary references include [Kafka 4.0 upgrade notes](https://kafka.apache.org/40/getting-started/upgrade/),
[Airflow best practices](https://airflow.apache.org/docs/apache-airflow/stable/best-practices.html),
[PostgreSQL ALTER TABLE](https://www.postgresql.org/docs/current/sql-altertable.html),
[PgBouncer features](https://www.pgbouncer.org/features.html),
[SQLite WAL](https://sqlite.org/wal.html), and
[ClickHouse Kafka Engine](https://clickhouse.com/docs/engines/table-engines/integrations/kafka).
The individual guides link the documentation relevant to their instructions.

## Reproduced locally

- `python -m pytest -q tests/test_data_roadmap_fixture.py`: ingest four
  synthetic records and replay the partition. Only two unique valid events
  contribute; total remains 200 cents; one invalid source offset is recorded.
  This fixture uses SQLite, not Kafka or ClickHouse. It does not measure a
  service's throughput, delivery guarantee or recovery time.
- The browser regression opens both routes at 320/1440, switches language,
  checks every stage and five exit criteria, and loads each guide. No live
  database, stream pipeline, or production change was run.

The roadmap and guide 10 records describe editorial review only. Guide 19
records a local synthetic fixture, with no learning or production metrics.
