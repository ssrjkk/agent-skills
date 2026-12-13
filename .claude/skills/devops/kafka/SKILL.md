---
name: kafka
description: "Review Kafka partition ordering, producer delivery, consumer offsets, and durability contracts."
category: devops
tags: [kafka, event-streaming, message-queue, topics, consumers, partitioning, streaming]
models: [sonnet, opus, gpt-6, gemini-3, glm-5]
version: 1.1.0
created: 2026-09-26
updated: 2026-12-13
author: ssrjkk
---
# Kafka producer and consumer contracts

## When to Use

Use for durable streams whose partitioning, retries, and replay must be explicit.

## Dependencies

```bash
python -m pip install confluent-kafka==2.14.2
```

## Quick Start

Save as `demo.py` and run `python demo.py`. The loopback placeholder is not an operating broker and no records are sent.

```python
from confluent_kafka import Producer

client = Producer({
    "enable.idempotence": True,
    "acks": "all",
    "max.in.flight.requests.per.connection": 5,
    "log_level": 0,
})
# No bootstrap addresses, publish call, consumer, or broker.
assert isinstance(client, Producer)
print("Kafka producer configuration accepted")
```

## Examples

```text
Delivery callback -> successful broker acknowledgment or classified error.
Consumer -> finish durable effect before advancing the committed offset.
```

## Step-by-Step

1. Choose a stable key where per-key order matters; Kafka only orders records within a partition.
2. Review producer idempotence, acknowledgments, retries, replication, and broker min ISR together. None is a universal loss-prevention guarantee.
3. Expose delivery errors through callbacks and handle unsent messages returned by a bounded flush.
4. For at-least-once processing, commit only through contiguous completed offsets and make external effects idempotent. A duplicate-safe effect alone is not exactly-once. For Kafka-to-Kafka transactions, wire offsets and output into the same transaction and use read_committed. External sinks need separate guarantees.

## Validation

The offline Python client accepts the demonstrated producer options. This does not verify delivery, broker durability, offset commits, transactions, rebalance, or throughput.

## Troubleshooting

Lag grows: inspect processing duration, available consumers relative to partition count, retries and rebalance. Do not reset offsets without an approved replay plan.

## Primary Sources

- [Apache Kafka producer configs](https://kafka.apache.org/documentation/#producerconfigs)
- [Apache Kafka design and guarantees](https://kafka.apache.org/documentation/#semantics)
- [Confluent Python API](https://docs.confluent.io/platform/current/clients/confluent-kafka-python/html/index.html)
