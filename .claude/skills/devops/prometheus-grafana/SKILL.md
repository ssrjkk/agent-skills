---
name: prometheus-grafana
description: "Set up monitoring with Prometheus and Grafana: metrics, exporters, alerting rules, dashboards, and SLO tracking. Use for observability."
category: devops
tags: [prometheus, grafana, monitoring, metrics, alerting, dashboards, observability]
models: [sonnet, opus, gpt-6, gemini-3, glm-5]
version: 1.0.0
created: 2026-09-26
updated: 2026-09-28
author: ssrjkk
---
# Prometheus and Grafana

> Check alert semantics before graphing and paging on them.

## Quick Start

Save the complete Python block below as `demo.py` and run it. The fixture uses only synthetic data.

```bash
python3 -I -S demo.py
```

## When to Use

- Use Prometheus for bounded time-series metrics and Grafana for inspection and dashboards.
- Choose one routing owner per alert; avoid duplicating identical alerts in multiple rulers.

## Best Practices

- For counters, apply rate before aggregation so instance resets remain visible.
- Distinguish missing series, zero denominators and zero errors. Test alert expression and No Data behavior separately.
- Do not expose stock Grafana credentials or publish unpinned/demo container commands as production setup.

## Dependencies

Python 3.11+ and its standard library; no downloads, credentials, or network.

## Examples

```python
from math import isfinite

def threshold(samples: list[float | None], bound: float, periods: int) -> list[str]:
    if periods < 1 or not isfinite(bound):
        raise ValueError("invalid threshold configuration")
    streak = 0
    states = []
    for sample in samples:
        if sample is None or not isfinite(sample):
            streak = 0
            states.append("no_data")
        elif sample > bound:
            streak += 1
            states.append("firing" if streak >= periods else "pending")
        else:
            streak = 0
            states.append("normal")
    return states

assert threshold([1.0, 1.01, 1.02, None, 2.0, 3.0, 0.0], 1.0, 2) == [
    "normal", "pending", "firing", "no_data", "pending", "firing", "normal",
]
assert threshold([float("nan")], 1.0, 1) == ["no_data"]
print("alert threshold and no-data fixture: PASS")
```

## Step-by-Step

1. Use recording rules for repeated queries and keep compatible labels on both sides of a division.
2. Run promtool check rules and promtool test rules with a version matching the deployed Prometheus.
3. Include rule tests for threshold, persistence, recovery and missing targets.
4. Set an explicit Grafana no-data/error behavior and verify notification routing separately.

## Validation

- The toy threshold uses consecutive observations, not Prometheus evaluation timestamps or Grafana state transitions; use native test files for those.

## Troubleshooting

- If a dashboard shows zero while alerts report no data, inspect null transforms, scraper health, and query label matching.

## Native alerts.yml

A simple queue-depth alert for a single service. Use a separate missing-series rule scoped by expected target inventory.

```yaml
groups:
  - name: demo
    rules:
      - alert: QueueDeep
        expr: demo_queue_depth > 10
        for: 2m
```

## Native alerts.test.yml

Save beside alerts.yml. Run promtool check rules alerts.yml and promtool test rules alerts.test.yml.

```yaml
rule_files: [alerts.yml]
evaluation_interval: 1m
tests:
  - interval: 1m
    input_series:
      - series: 'demo_queue_depth{job="demo"}'
        values: '10 11 12 13 9'
    alert_rule_test:
      - eval_time: 2m
        alertname: QueueDeep
        exp_alerts: []
      - eval_time: 3m
        alertname: QueueDeep
        exp_alerts:
          - exp_labels:
              job: demo
      - eval_time: 4m
        alertname: QueueDeep
        exp_alerts: []
```

## Resources

- [Prometheus: Unit testing rules](https://prometheus.io/docs/prometheus/latest/configuration/unit_testing_rules/)
- [Grafana: No Data and Error states](https://grafana.com/docs/grafana/latest/alerting/fundamentals/alert-rule-evaluation/nodata-and-error-states/)
