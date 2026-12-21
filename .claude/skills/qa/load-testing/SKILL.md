---
name: load-testing
description: "Model load tests honestly: open versus closed workload models, nearest-rank percentiles from raw samples, error budgets and SLO thresholds checked by a report script."
category: qa
tags: [load-testing, performance, slo, percentiles, latency, qa, k6, locust]
models: [sonnet, opus, gpt-6, gemini-3, glm-5]
version: 1.0.0
created: 2026-12-21
updated: 2026-12-21
author: ssrjkk
---

# Load Testing

> An average latency of 346 ms with a p99 of 2.2 seconds is not a fast API. Load tests exist to find that out before your customers do.

## Quick Start
1. Write the question and the SLO first: for example "p95 ≤ 600 ms, p99 ≤ 1000 ms, error rate ≤ 1 % at 2 RPS for 10 minutes".
2. Save the latency samples (`latency_ms status` per line) and run `python load_report.py samples.txt 10`; the script reports nearest-rank percentiles, throughput, error rate and every SLO breach.
3. Rerun after each fix on the same profile and keep the raw samples with the report.

## When to Use
- Before launching or scaling a feature, changing a database or adding a heavy dependency on the request path.
- When someone quotes an average response time and you need the tail: p95, p99 and the error rate.
- When choosing between load generator settings and you cannot explain what open and closed models measure.
- For server-side resource analysis see `devops/sre-slos` and `devops/observability-sre-highload`; for browser-side metrics see `frontend/web-performance`.

## Best Practices
- **Question and SLO before the tool.** Write the load profile, the duration and numeric pass/fail thresholds (latency percentiles and error rate) before running anything. A load test without thresholds is just traffic.
- **Pick the workload model on purpose.** An open model sends requests at a fixed arrival rate (k6 `constant-arrival-rate`, Gatling open injection): when the server slows, requests queue and latency grows honestly. A closed model keeps N users looping with think time (Locust `wait_time`): when the server slows, the generator sends less — coordinated omission hides the tail. Use open arrival for SLO checks; state the model in the report.
- **Report percentiles from raw samples.** Use nearest-rank or histogram percentiles: p50, p95, p99 and the maximum. Show the mean only next to them, never instead of them; one 2.2 s request disappears in an average of 20 samples.
- **Ramp up, hold, ramp down.** Exclude warm-up (JIT, caches, connection pools, autoscaling) from the measurement window, hold the steady state long enough to catch garbage collection, pool exhaustion and queue growth (usually 10–30 minutes), and record the generator's own resource usage so you know it was not the bottleneck.
- **Count errors correctly.** Separate 5xx and timeouts (server failures) from 4xx (often bad test data) and from connection resets; put an error budget in the SLO and fail the run on it, not only on latency.
- **Make the load realistic.** Production-like data volumes, authentication, payload mix and network distance; use test accounts, never real customer data; never point a load test at third-party services without permission.
- **Know when to stop.** Define abort conditions (for example error rate above 10 % for 60 seconds or p95 above five times the SLO) so the test stops before it becomes an incident; run in staging, or in production only with approval and a rollback plan.
- **Read latency with Little's law.** Requests in flight = arrival rate × average latency; a pool of 20 connections at 2 RPS tolerates 10 s of latency, at 200 RPS only 100 ms. Correlate breaches with pools, CPU, locks and queue depth instead of guessing.
- **Keep profiles and results in version control.** The scenario script, the seed data version and the report belong together so two runs can be compared; a regression is a change against a baseline.

## Dependencies
Python 3.10+ and the standard library (`math`, `pathlib`) for the report script. A load generator (k6, Locust, Gatling, JMeter, vegeta) for the real test.

## Examples

Raw samples from a slow run, `samples-slow.txt` (one request per line: milliseconds and HTTP status):

```text
50 200
55 200
60 200
65 200
70 200
75 200
80 200
85 200
90 200
95 200
100 200
105 200
110 200
115 200
120 200
400 200
650 200
900 200
1500 200
2200 503
```

The report script `load_report.py`: nearest-rank percentiles, throughput, error rate and SLO breaches; exit code 1 when any threshold is exceeded.

```python
from pathlib import Path
import math
import sys

SLO = {"p95_ms": 600, "p99_ms": 1000, "error_rate_pct": 1.0}


def percentile(values: list[float], pct: float) -> float:
    """Nearest-rank percentile: the value a real request saw, with no interpolation."""
    ordered = sorted(values)
    rank = math.ceil(len(ordered) * pct / 100)
    return ordered[max(1, rank) - 1]


def report(rows: list[tuple[float, int]], seconds: float) -> dict[str, float]:
    latencies = [ms for ms, _ in rows]
    errors = sum(1 for _, status in rows if status >= 500)
    return {
        "requests": len(rows),
        "rps": round(len(rows) / seconds, 1),
        "error_rate_pct": round(100 * errors / len(rows), 2),
        "mean_ms": round(sum(latencies) / len(latencies), 1),
        "p50_ms": percentile(latencies, 50),
        "p95_ms": percentile(latencies, 95),
        "p99_ms": percentile(latencies, 99),
    }


def breaches(metrics: dict[str, float]) -> list[str]:
    return [f"{key} {metrics[key]} > {limit}" for key, limit in SLO.items() if metrics[key] > limit]


if __name__ == "__main__":
    rows: list[tuple[float, int]] = []
    for line in Path(sys.argv[1]).read_text(encoding="utf-8").splitlines():
        if line.strip():
            latency, status = line.split()
            rows.append((float(latency), int(status)))
    metrics = report(rows, float(sys.argv[2]))
    print(" ".join(f"{key}={value}" for key, value in metrics.items()))
    problems = breaches(metrics)
    print("\n".join(f"breach: {problem}" for problem in problems) if problems else "SLO OK")
    raise SystemExit(1 if problems else 0)
```

What the report prints for the slow run, and the same report on a clean run (`samples-ok.txt`) that passes:

```text
$ python load_report.py samples-slow.txt 10
requests=20 rps=2.0 error_rate_pct=5.0 mean_ms=346.2 p50_ms=95.0 p95_ms=1500.0 p99_ms=2200.0
breach: p95_ms 1500.0 > 600
breach: p99_ms 2200.0 > 1000
breach: error_rate_pct 5.0 > 1.0

Clean sample samples-ok.txt:
50 200
55 200
60 200
65 200
70 200
75 200
80 200
85 200
90 200
95 200
100 200
105 200
110 200
115 200
120 200
300 200
350 200
400 200
500 200
550 200

$ python load_report.py samples-ok.txt 10
requests=20 rps=2.0 error_rate_pct=0.0 mean_ms=168.8 p50_ms=95.0 p95_ms=500.0 p99_ms=550.0
SLO OK
```

Choosing the workload model and the SLO:

```text
question        open model (arrival rate)                 closed model (fixed users + think time)
what it models  requests arrive at a target RPS           N users, each waits and then sends the next request
tool setting    k6 constant-arrival-rate, Gatling open    Locust users + wait_time, k6 constant-vus
failure mode    true saturation: latency grows with load  generator slows down when the server slows (coordinated omission)
report          percentiles from raw samples              percentiles, remembering the generator's pacing bias
SLO example     p95 <= 600 ms, p99 <= 1000 ms, errors <= 1 % over a 10-minute steady state
```

## Step-by-Step
1. Write the question, the load profile (arrival rate or users, ramp, steady state, duration) and numeric SLO thresholds.
2. Pick an open model for SLO checks or a closed model when modelling real user pacing; write down which one and why.
3. Warm up and discard the warm-up period; keep raw per-request samples (`latency status`) from the steady state.
4. Run the report script; compare p50/p95/p99 and the error rate against the SLO; do not average away the tail.
5. For each breach, find the bottleneck on the server: connection pool, CPU, locks, slow query, downstream call; use `database/query-plans` for SQL.
6. Fix one cause, rerun the identical profile, and compare with the baseline report stored next to the scenario script.
7. Record the final numbers, the model, the duration and the commit in the release notes or pull request.

## Validation
- `python load_report.py samples-slow.txt 10` exits 1, prints `p50_ms=95.0 p95_ms=1500.0 p99_ms=2200.0` inside the metrics line and three breaches: `p95_ms 1500.0 > 600`, `p99_ms 2200.0 > 1000`, `error_rate_pct 5.0 > 1.0`.
- `python load_report.py samples-ok.txt 10` exits 0 and prints `p95_ms=500.0 p99_ms=550.0` with `SLO OK`.
- Percentiles use the nearest-rank method (no interpolation): with 20 sorted samples, p95 is the 19th value and p99 the 20th; errors count only statuses 500 and above.
- The script measures a sample file, not a live system: the real test still needs a generator, a production-like environment and the chosen workload model recorded in the report.

## Troubleshooting
- The generator reports a fast API while users complain: it is probably a closed model hiding coordinated omission; switch to constant arrival rate and compare p99.
- Average looks fine but the SLO fails: expected — the mean hides the tail; report percentiles and look for the slow subset (endpoint, payload, tenant).
- p99 is high only at the end of the run: check ramp-down or a queue draining; measure the steady-state window only.
- Errors spike immediately: bad test data or auth (4xx) is not server capacity; separate 4xx from 5xx and fix the scenario first.
- Latency grows linearly with test duration: look for a leak or an unbounded queue; compare memory and pool metrics with the ramp.
- The load generator CPU is saturated: the tool, not the system, is the bottleneck; add generators or lower the per-generator rate.
- Numbers change every run: pin the data set, seeds, instance sizes and duration; compare only identical profiles.

## Primary Sources
- [Grafana k6: open and closed models](https://grafana.com/docs/k6/latest/using-k6/scenarios/concepts/open-vs-closed/) · [k6: thresholds](https://grafana.com/docs/k6/latest/using-k6/thresholds/)
- [Locust documentation](https://docs.locust.io/en/stable/) · [Gatling documentation](https://docs.gatling.io/)
- [Gil Tene: how NOT to measure latency (coordinated omission)](https://www.infoq.com/presentations/latency-response-time/) · [Google SRE Book: handling overload](https://sre.google/sre-book/handling-overload/)
