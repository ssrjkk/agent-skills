---
name: loki
description: "Plan Grafana Loki stream labels, collect with supported agents, and design bounded LogQL queries."
category: devops
tags: [loki, logging, logql, grafana, log-aggregation, retention]
models: [sonnet, opus, gpt-6, gemini-3, glm-5]
version: 1.1.0
created: 2026-09-29
updated: 2026-12-13
author: ssrjkk
---
# Loki log labels and queries

## When to Use

Plan Loki streams and keep log queries useful under realistic cardinality. Use Grafana Alloy or a supported collector for new deployments; Promtail reached EOL March 2, 2026.

## Dependencies

```bash
python --version
```

## Quick Start

Save as `demo.py` and run `python demo.py`. This dry run groups synthetic events by planned index labels; nothing is shipped.

```python
def index_labels(event: dict[str, str]) -> dict[str, str]:
    return {name: event[name] for name in ("service_name", "environment")}

events = [
    {"service_name": "reports", "environment": "demo", "request_id": "r1", "level": "error"},
    {"service_name": "reports", "environment": "demo", "request_id": "r2", "level": "info"},
]
streams = {tuple(sorted(index_labels(event).items())) for event in events}
assert len(streams) == 1
assert all("request_id" not in index_labels(event) for event in events)
print("Loki stream label plan OK")
```

## Examples

```text
Index: predictable service and environment labels.
Body/approved structured metadata: request identifiers and other fields unsuitable for the index.
```

```logql
{service_name="reports",environment="demo"} | json | __error__="" | level="error"
```

## Step-by-Step

1. Define allowlisted low-cardinality labels. Review combinations, not just counts of individual values; do not index request IDs.
2. Before collection, minimize or redact sensitive data. Structured metadata is not a secret store.
3. Query by a selective stream and bounded time range. Use parser stages and apply an error filter after the parsing stage if necessary.
4. Set tenant retention, storage, compactor behavior and query limits according to the deployed Loki version. Verify the log pipeline and retention with staging data.

## Validation

The local plan groups two request IDs into one stream and excludes the IDs from the label set. It does not validate Loki, LogQL execution, retention or performance.

## Troubleshooting

Missing logs: check collector source, tenant routing, timestamps, labels and ingestion errors. Many small streams: review labels that vary per instance, request or user.

## Primary Sources

- [Grafana Loki labels](https://grafana.com/docs/loki/latest/get-started/labels/)
- [LogQL log queries](https://grafana.com/docs/loki/latest/query/log_queries/)
- [Promtail migration to Alloy](https://grafana.com/docs/grafana-cloud/send-data/alloy/set-up/migrate/from-promtail/)
