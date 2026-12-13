---
name: mysql
description: "Use MySQL/InnoDB for relational workloads with transactions, indexed reads and database-enforced constraints. This recipe targets the MySQL 8.4 LTS line, not MariaDB."
category: database
tags: [mysql, database, innodb, indexing, transactions, replication, sql]
models: [sonnet, opus, gpt-6, gemini-3, glm-5]
created: 2026-09-29
author: ssrjkk
version: 1.1.0
updated: 2026-12-13
---
# MySQL

## Quick Start

Run against an existing disposable MySQL 8.4 instance bound to loopback and a scratch database. Give the exercise user access only to that database and permission for temporary tables. The client prompts for the password; keep it out of shell history.

```bash
mysql --protocol=TCP -h 127.0.0.1 -u skill_user -p --batch --skip-column-names skill_audit < examples/orders.sql
```

## When to Use

Use MySQL/InnoDB for relational workloads with transactions, indexed reads and database-enforced constraints. This recipe targets the MySQL 8.4 LTS line, not MariaDB.

## Step-by-Step

1. Keep the table InnoDB and choose types that reflect the domain: integer cents or `DECIMAL` for money, never floating point. Use `utf8mb4` for text and decide whether comparisons must be accent/case-sensitive.

2. Design composite indexes around equality filters, range scans and sorting; the leading prefix matters. Measure write overhead and plan changes before adding another index.

3. Keep transactions short and lock rows in a consistent order. Retry the entire idempotent transaction after a deadlock with bounded backoff; do not retry an unknown commit outcome indiscriminately.

4. Do not put production DDL inside a DML rollback plan: many MySQL DDL statements commit implicitly. Review how migration algorithms and metadata locks behave before deploying a large change.

5. Compare optimizer estimates with real timings on representative data. `EXPLAIN ANALYZE` executes the statement; use bounded reads in a safe environment and do not treat it as a dry run.

## Examples

[Runnable fixture](./examples/orders.sql)

The fixture also includes this plan inspection:

```sql
EXPLAIN SELECT id, total_cents FROM skill_orders
WHERE account_id = 1 ORDER BY created_at DESC, id DESC LIMIT 20;
```

## Validation

The first two output lines must be ID 2 with 700, then ID 1 with 250 separated by tabs. A value of 999 means the rollback check failed. No row from account 2 should appear.

The exact script reproduced these rows on MySQL Community 8.4.13 with InnoDB. For this fixture, the plan reported type `ref` and key `skill_orders_account_created_idx`; that plan choice does not generalize to every data distribution.

## Troubleshooting

A tiny table need not use the index. On application copies, check rows examined, index choice, sorts, lock waits, and replica lag. Replicas are not backups and can return stale reads.

## Sources

- [InnoDB transaction model](https://dev.mysql.com/doc/refman/8.4/en/innodb-transaction-model.html)
- [Multiple-column indexes](https://dev.mysql.com/doc/refman/8.4/en/multiple-column-indexes.html)
- [Implicit commits](https://dev.mysql.com/doc/refman/8.4/en/implicit-commit.html)
