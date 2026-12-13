---
name: embeddings
description: "Work with text embeddings: model selection, vectorization, similarity, clustering, and caching for search and retrieval. Use for semantic representation of text."
category: ai
tags: [embeddings, vectors, similarity, semantic-search, nlp, representation]
models: [sonnet, opus, gpt-6, gemini-3, glm-5]
version: 1.0.0
created: 2026-09-29
updated: 2026-09-29
author: ssrjkk
---
# Embeddings

> Choose and validate vector representations before using them for retrieval.

## Quick Start

Save the complete Python block below as `demo.py` and run it. The fixture uses only synthetic data.

```bash
python3 -I -S demo.py
```

## When to Use

- Use vectors when wording differs but intent should match.
- Keep a lexical baseline for exact names, errors, or identifiers.

## Best Practices

- For cosine, normalize both vectors or divide by both norms; raw dot product is not cosine.
- Use a cache/index namespace that includes the model identifier and version, preprocessing revision, embedding dimensions and normalization convention.
- Keep query and document vectors in the same compatible space; some models require different query/document prefixes. Never log private input text as a cache key.

## Dependencies

Python 3.11+ and its standard library; no downloads, credentials, or network.

## Examples

```python
from math import fsum, hypot, isclose, isfinite

Vector = tuple[float, ...]

def unit(vector: Vector) -> Vector:
    if not vector or not all(isfinite(x) for x in vector):
        raise ValueError("expected a finite non-empty vector")
    scale = max(map(abs, vector))
    if scale == 0:
        raise ValueError("zero vector")
    scaled = tuple(x / scale for x in vector)
    norm = hypot(*scaled)
    return tuple(x / norm for x in scaled)

def cosine(a: Vector, b: Vector) -> float:
    if len(a) != len(b):
        raise ValueError("dimension mismatch")
    score = fsum(x * y for x, y in zip(unit(a), unit(b), strict=True))
    return max(-1.0, min(1.0, score))

docs: dict[str, Vector] = {"billing": (0.0, 4.0), "deploy": (2.0, 0.0)}
assert isclose(cosine((20.0, 0.0), docs["deploy"]), 1.0)
assert isclose(cosine((1e308, 1e308), (1.0, 1.0)), 1.0)
assert sorted(docs, key=lambda key: (-cosine((1.0, 0.0), docs[key]), key))[0] == "deploy"
for bad in [(0.0, 0.0), (1.0,), (float("nan"), 1.0)]:
    try:
        cosine((1.0, 0.0), bad)
    except ValueError:
        pass
    else:
        raise AssertionError(f"accepted {bad}")
print("cosine: PASS")
```

## Step-by-Step

1. Create held-out query/relevant IDs and a lexical baseline.
2. Pin encoder and index provenance; re-embed into a new collection when incompatible.
3. Compare exact cosine to your approximate index with the same authorized corpus and k.
4. Choose dimensions and indexing settings with recall, p95 latency and cost measured together.

## Validation

- The fixture verifies stable top-1, scale invariance, and invalid vector rejection. Its hand-written vectors are not model embeddings.
- For multiple relevant documents, compute recall@k per query as retrieved relevant IDs divided by all judged relevant IDs, then average. Report how queries without judgments are handled.

## Troubleshooting

- If rankings drift after an upgrade, first compare old/new index versions and preprocessing, not similarity thresholds.

## Resources

- [OpenAI: Vector embeddings](https://developers.openai.com/api/docs/guides/embeddings)
