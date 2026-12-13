---
name: vector-databases
description: "Use vector retrieval for semantic matching when a lexical or exact lookup baseline cannot meet your relevance goals. Use the simplest approach that meets measured recall and latency."
category: database
tags: [vector-db, embeddings, hnsw, similarity-search, rag, retrieval, pgvector]
models: [sonnet, opus, gpt-6, gemini-3, glm-5]
created: 2026-09-25
author: ssrjkk
version: 1.1.0
updated: 2026-12-13
---
# Vector Databases

## Quick Start

The Qdrant client exercise uses an in-memory collection, synthetic two-dimensional vectors and exact search. It downloads no embedding model and connects to no service.

```bash
python -m pip install 'qdrant-client==1.20.1'
python examples/retrieval.py
```

## When to Use

Use vector retrieval for semantic matching when a lexical or exact lookup baseline cannot meet your relevance goals. Use the simplest approach that meets measured recall and latency.

## Step-by-Step

1. For a PostgreSQL comparison use a scratch database with the pgvector extension already enabled. The fixture uses a temporary table; it does not install extensions or leave state.

2. Record the embedding model, version, dimensions and distance metric for each index. Follow the model's query/document encoding instructions; never mix incompatible embeddings in one index.

3. Keep an exact baseline. Add HNSW only when benchmarked recall and latency justify build/memory costs; evaluate IVFFlat on populated representative data and compare it rather than assuming it wins at scale.

4. Use metadata filters for relevance, not as your only authorization control. Restrict access at the service boundary and test cross-scope isolation independently.

5. With approximate search, restrictive filters can underfill top-k depending on the backend. Measure per filter cohort, inspect pgvector iterative scans where applicable, and use the distance operator that matches the index operator class.

## Examples

[Runnable fixture](./examples/retrieval.py)

[pgvector SQL](./examples/retrieval.sql)

```bash
psql -X -v ON_ERROR_STOP=1 -h 127.0.0.1 -U skill_user -d skill_audit -f examples/retrieval.sql
```

## Validation

Expect IDs 1 and 3; the near duplicate with scope b must not appear. For pgvector cosine distance, smaller is nearer; `1 - distance` is similarity, not probability.

Verified the local Qdrant client 1.20.1 and pgvector 0.8.1 on PostgreSQL 17.5/PGlite 0.4.3. Neither exact fixture tests ANN index speed or server-side access controls.

## Troubleshooting

Benchmark ANN recall@k against exact results and measure p95 latency under representative filters. Separately evaluate relevance against human labels and compare lexical, hybrid and reranked variants.

## Sources

- [Qdrant Python client](https://python-client.qdrant.tech/quickstart)
- [pgvector operators and indexing](https://github.com/pgvector/pgvector)
