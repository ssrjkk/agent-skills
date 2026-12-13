---
name: system-design
description: "Design scalable systems: requirements, architecture, data models, trade-offs, and scaling strategies. Use for architecture and interviews."
category: engineering
tags: [system-design, architecture, scalability, distributed-systems, trade-offs]
models: [sonnet, opus, gpt-6, gemini-3, glm-5]
version: "1.1.0"
created: 2026-09-29
updated: 2026-12-13
author: ssrjkk
---
# System Design

Start from workloads and failure semantics, not a list of infrastructure products. Separate capacity estimates, SLO targets, and measurements.

## Quick Start

For a simple event store, assume 2,000 peak and 500 average requests/s, 10% steady writes, one 1,000-byte payload per write, and seven days of retention. The average drives the storage estimate; the peak drives an independent throughput requirement.

## When to Use

- Choose a design before implementing a new system or relieving a measured bottleneck.
- Use a small worksheet when requirements are uncertain; do not substitute estimates for benchmarks.

## Step-by-Step

1. Ask who reads/writes, which data must survive, and how stale a successful read may be.
2. Define eligible requests, what counts as good, the measurement window and the target. A request-based error budget counts requests, not elapsed downtime.
3. Separate payload size, index/metadata overhead, replica copies and backups. Include burst duration and growth separately.
4. Start with an API and a durable store. Add a cache only with an acceptable stale-data policy; add a queue only when asynchronous completion and backlog recovery are acceptable.
5. Define what success means for writes, retry semantics (especially duplicates), and bounded timeout/retry budgets. Map the failure domain of each dependency.

## Examples

A starting topology and the alternative to examine if synchronous response time becomes a constraint:

```text
Client -> API -> Durable store
Alternative to evaluate: Client -> API -> Durable queue -> Worker -> Store
```

Save as `capacity.py` and run `python capacity.py`. It estimates retained payload and physical online copies, not disk sizing or measured capacity. Three copies count the primary plus two replica copies.

```python
# capacity.py
from decimal import Decimal

average_qps = 500
average_write_share = Decimal("0.10")
payload_bytes = 1_000
retention_seconds = 7 * 24 * 60 * 60
copies = 3

writes_per_second = average_qps * average_write_share
retained_bytes = writes_per_second * payload_bytes * retention_seconds
print(f"average writes/s: {writes_per_second:.0f}")
print(f"retained payload GB: {retained_bytes / 10**9:.2f}")
print(f"online copy payload GB: {copies * retained_bytes / 10**9:.2f}")

eligible = 1_000_000
success_target = Decimal("0.999")
print(f"allowed errors: {eligible * (1 - success_target):.0f}")
```

## Validation

- Expected fixed-example results: 50 writes/s average, 30.24 decimal GB retained payload, 90.72 decimal GB in three copies before overhead, 1,000 failed eligible requests allowed per million at a 99.9% request-based SLO.
- Before production, measure latency and success by workload and input size; test failure and recovery under known load. Record hardware, durability, clients, workload duration and run-to-run variance.
- Exercise retry-after-timeout and duplicate delivery in a separate integration test. A calculated error budget is not an SLO measurement.

## Troubleshooting

- Disk estimate is far too small: distinguish decimal GB from binary GiB and measure row/index/WAL/backup overhead separately.
- Replicas show stale results: document read-after-write behavior and route consistency-sensitive reads accordingly.
- Queues keep growing: observe age and arrival/service rates; adding workers helps only if the downstream dependency has headroom.

## References

- [Google SRE: Service Level Objectives](https://sre.google/sre-book/service-level-objectives/)
- [AWS Builders' Library: Timeouts, retries and backoff with jitter](https://builder.aws.com/content/3EumjoZascWd1oZiEgL8ORlv3qE/timeouts-retries-and-backoff-with-jitter)
