---
name: observability-sre-highload
description: "Implements full-stack Observability (VictoriaMetrics, Loki, Vector, OpenTelemetry, Beyla eBPF, Pyroscope), SRE SLI/SLO/Error Budgets, and Highload Stateful clusters (CloudNativePG, Kafka KRaft Strimzi, ClickHouse Keeper). Use for resilient high-throughput production systems."
category: devops
tags: [observability, sre, prometheus, opentelemetry, pyroscope, postgresql, kafka, clickhouse]
models: [sonnet, opus, gpt-6, gemini-3, glm-5]
version: 1.0.0
created: 2026-10-28
updated: 2026-10-28
author: ssrjkk
---
# High-load SRE Observability

> Build trustworthy service symptoms before adding telemetry infrastructure.

## Quick Start

Save the complete Python block below as `demo.py` and run it. The fixture uses only synthetic data.

```bash
python3 -I -S demo.py
```

## When to Use

- Use when request traffic or saturation varies and single-host averages hide user impact.
- Separate observations from rollout, failover and capacity changes.

## Best Practices

- Use request, error, latency and saturation signals, with bounded labels and explicit windows.
- Aggregate request/error counts before division. No traffic is not evidence of zero errors or success.
- Use sampling and retention that match the investigation; do not publish user IDs, paths with IDs or arbitrary query strings as labels.

## Dependencies

Python 3.11+ and its standard library; no downloads, credentials, or network.

## Examples

```python
from math import isclose

def ratio(shards: list[tuple[int, int]]) -> float | None:
    for bad, total in shards:
        if type(bad) is not int or type(total) is not int or not 0 <= bad <= total:
            raise ValueError("invalid event counts")
    all_events = sum(total for _, total in shards)
    return sum(bad for bad, _ in shards) / all_events if all_events else None

combined = ratio([(1, 1), (1, 999), (0, 0)])
assert combined is not None and isclose(combined, 0.002)
assert ratio([(0, 0)]) is None
assert ratio([(0, 100)]) == 0.0
try:
    ratio([(3, 2)])
except ValueError:
    pass
else:
    raise AssertionError("errors cannot exceed total")
print("weighted service signal: PASS")
```

## Step-by-Step

1. Define one user-facing signal with an owner and expected traffic.
2. Validate service and shard aggregation with unequal traffic and idle intervals.
3. Graph volume beside error ratio and alert on missing telemetry separately.
4. Correlate with release and trace data before attributing cause; capture what detection missed in the incident review.

## Validation

- The fixture uses already-windowed synthetic counts. It proves traffic-weighting and no-data handling, not PromQL or load performance.

## Troubleshooting

- If a low-traffic zone dominates a chart, check whether a dashboard averaged percentages rather than combining counts.

## Resources

- [Google SRE: Monitoring distributed systems](https://sre.google/sre-book/monitoring-distributed-systems/)
- [Prometheus: The rate function](https://prometheus.io/docs/prometheus/latest/querying/functions/#rate)
