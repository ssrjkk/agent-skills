---
name: sre-slos
description: "Define reliability with SRE practices: SLIs, SLOs, error budgets, and data-driven deploy decisions. Use for balancing features with reliability."
category: devops
tags: [sre, sli, slo, sla, reliability, monitoring]
models: [sonnet, opus, gpt-6, gemini-3, glm-5]
version: 1.0.0
created: 2026-05-14
updated: 2026-09-29
---
# Service Level Objectives

> Define the error budget and alert on its consumption across useful windows.

## Quick Start

Save the complete Python block below as `demo.py` and run it. The fixture uses only synthetic data.

```bash
python3 -I -S demo.py
```

## When to Use

- Use for a user journey with a clear good-event and total-event definition.
- Exclude only explicitly agreed events; missing telemetry needs a separate signal.

## Best Practices

- Express objectives as fractions in calculation: 99.9% is 0.999. Burn rate is observed bad fraction divided by the allowed bad fraction.
- Apply the same event definition in both short and long windows. A page should require both windows for one alert tier.
- Choose thresholds from tolerated budget consumption and window lengths, not from unrelated example percentages.

## Dependencies

Python 3.11+ and its standard library; no downloads, credentials, or network.

## Examples

```python
from math import isclose

def burn(bad: int, total: int, target: float) -> float | None:
    if not 0 < target < 1 or not 0 <= bad <= total:
        raise ValueError("invalid target or counts")
    return bad / total / (1 - target) if total else None

def should_page(short: float | None, long: float | None, limit: float) -> bool:
    return short is not None and long is not None and short > limit and long > limit

rate = burn(20, 1_000, 0.999)
assert rate is not None and isclose(rate, 20)
assert should_page(rate, burn(200, 10_000, 0.999), 14.4)
assert not should_page(rate, burn(5, 10_000, 0.999), 14.4)
assert not should_page(burn(0, 0, 0.999), rate, 14.4)
assert isclose(0.02 * 30 * 24 / 1, 14.4)
print(" multiwindow error-budget burn: PASS".strip())
```

## Step-by-Step

1. Pick a service window and pin eligible-event definitions and source.
2. Set severity and window pairs with an on-call owner. For example, 2% budget consumption in one hour of a 30-day window corresponds to 14.4× burn under steady traffic.
3. Test threshold and empty/low traffic separately. Use synthetic probes when volume is too small for stable request math.
4. Review periods, alert firing and operational response with service owners; record known limitations.

## Validation

- The fixture uses synthetic counts; it is not a custom Kubernetes SLO API, live alert configuration, or page-volume prediction.

## Troubleshooting

- If near-idle traffic pages constantly, inspect denominators and consider a scoped minimum-volume criterion plus independent missing-traffic alerts.

## Resources

- [Google SRE Workbook: Alerting on SLOs](https://sre.google/workbook/alerting-on-slos/)
