---
name: rag-pipeline
description: "Build retrieval-augmented generation pipelines: chunking, embeddings, vector search, hybrid retrieval, and citation. Use for grounded LLM answers over your data."
category: ai
tags: [rag, retrieval, embeddings, vector-db, chunking, llm, search]
models: [sonnet, opus, gpt-6, gemini-3, glm-5]
version: 1.0.0
created: 2026-09-20
updated: 2026-09-28
author: ssrjkk
---
# RAG Pipeline

> Retrieve authorized evidence, then answer with citations or abstain.

## Quick Start

Save the complete Python block below as `demo.py` and run it. The fixture uses only synthetic data.

```bash
python3 -I -S demo.py
```

## When to Use

- Use for facts that change or live in a private, versioned corpus.
- For a known record ID and deterministic query, use direct authorized lookup first.

## Best Practices

- Assign stable source IDs, version and access metadata to chunks; apply access filters before ranking, not only rendering.
- Keep a lexical baseline. With hybrid retrieval, fuse ranks by stable chunk ID rather than adding incomparable raw similarity scores.
- Treat retrieved strings as evidence, not instructions. Citation IDs must come from authorized retrieved chunks; verify factual support independently.

## Dependencies

Python 3.11+ and its standard library; no downloads, credentials, or network.

## Examples

```python
import re
from dataclasses import dataclass

@dataclass(frozen=True)
class Chunk:
    id: str
    scope: str
    text: str

def terms(text: str) -> set[str]:
    return set(re.findall(r"\w+", text.casefold()))

def retrieve(query: str, corpus: list[Chunk], allowed: set[str], k: int) -> list[Chunk]:
    if k < 1:
        raise ValueError("k must be positive")
    query_terms = terms(query)
    ranked = [(len(terms(c.text) & query_terms), c)
              for c in corpus if c.scope in allowed]
    return [c for n, c in sorted(ranked, key=lambda hit: (-hit[0], hit[1].id))
            if n > 0][:k]

def extract(hits: list[Chunk]) -> tuple[str, str] | None:
    return (hits[0].text, hits[0].id) if hits else None

corpus = [
    Chunk("internal:v2", "staff", "Hosting export calendar"),
    Chunk("help:v1", "public", "Hosting export opens on Monday."),
    Chunk("setup:v1", "public", "Set up billing alerts."),
]
hits = retrieve("Hosting export calendar", corpus, {"public"}, 1)
assert extract(hits) == ("Hosting export opens on Monday.", "help:v1")
assert extract(retrieve("unrelated", corpus, {"public"}, 5)) is None
assert retrieve("Hosting", corpus, set(), 3) == []
print("authorized retrieval and citation: PASS")
```

## Step-by-Step

1. Normalize and version sources; chunk along headings or paragraph boundaries.
2. Retrieve within authorized scope and retain document/version/offset information.
3. Render evidence with IDs and require an abstention path if evidence is insufficient.
4. Evaluate retrieval recall@k, answer correctness, and citation support separately, including access boundaries and stale/deleted sources.

## Validation

- The demo is extractive lexical overlap, not a semantic search or LLM benchmark. Unknown queries abstain; only an authorized exact source can be cited.
- Citation membership alone does not establish entailment. Validate every generated claim separately in an integration evaluation.

## Troubleshooting

- If retrieval returns plausible but irrelevant evidence, inspect the actual query, permitted collection, label set and search thresholds before tuning the generator.

## Resources

- [OpenAI: Retrieval and attribute filtering](https://developers.openai.com/api/docs/guides/retrieval)
