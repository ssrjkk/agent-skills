---
name: mongodb
description: "Use MongoDB when aggregates are naturally documents and the access patterns justify embedding. Use references for unbounded or independently updated relations."
category: database
tags: [mongodb, nosql, document-db, queries, indexes, aggregation, atlas]
models: [sonnet, opus, gpt-6, gemini-3, glm-5]
created: 2026-09-26
author: ssrjkk
version: 1.1.0
updated: 2026-12-13
---
# MongoDB

## Quick Start

Run the in-memory fixture from this directory in a disposable virtual environment. It does not contact MongoDB. To exercise PyMongo against a real server, omit `--mock` only with a throwaway unauthenticated MongoDB instance bound to loopback; the script creates and drops its own random collection.

```bash
python -m pip install 'pymongo==4.20.3' 'mongomock==4.3.0'
python examples/orders.py --mock
```

## When to Use

Use MongoDB when aggregates are naturally documents and the access patterns justify embedding. Use references for unbounded or independently updated relations.

## Step-by-Step

1. Embed bounded values usually fetched with the parent; reference large relations, separate ownership or independently updated objects. Define BSON types deliberately and enforce invariants with schema validation and unique indexes when appropriate.

2. Start with equality fields, then evaluate sort versus range with real selectivity. Match the index to the equality/sort shape, add a deterministic tie-breaker, and prefer bounded keyset pagination for deep pages.

3. A single-document write is atomic. Reach for multi-document transactions only after evaluating the model; they require a replica set or sharded cluster, not a standalone server.

4. In aggregation, filter with `$match` where it reduces fan-out, track documents flowing into expensive stages and benchmark `$lookup` with representative cardinalities.

5. Use an authenticated least-privilege app identity, TLS and restricted networking outside the disposable exercise. Choose write concern and read preference for the required consistency, and verify backup restores separately from replication.

## Examples

[Runnable fixture](./examples/orders.py)

Planning query for an active practice table (for MongoDB, a seeded orders collection):

```javascript
db.orders.find({account_id: 1}).sort({created_at: -1, _id: -1}).limit(20).explain("executionStats")
```

## Validation

The fixture asserts IDs b then a and amounts 700 and 250 for account 1. Mock success says nothing about plans, storage, replication, transactions, or authentication.

The [native CI fixture](https://github.com/ssrjkk/agent-skills/actions/runs/49067367361/job/150932729373) ran on MongoDB 8.0.40 with PyMongo 4.20.3. It returned the same two ordered rows as the mock. Query plans, authentication, transactions, replication and performance were not verified.

## Troubleshooting

For a slow real query, use `explain('executionStats')` with representative data. Compare keys/docs examined to rows returned and check for blocking sorts; a collection scan on a tiny fixture need not be a defect.

## Sources

- [Equality, Sort, Range](https://www.mongodb.com/docs/manual/tutorial/equality-sort-range-guideline/)
- [Transactions](https://www.mongodb.com/docs/manual/core/transactions/)
- [PyMongo](https://www.mongodb.com/docs/languages/python/pymongo-driver/current/)
