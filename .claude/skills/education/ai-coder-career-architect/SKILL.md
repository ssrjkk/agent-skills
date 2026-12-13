---
name: ai-coder-career-architect
description: "Build an engineering portfolio and evidence-backed resume; rehearse system-design tradeoffs without invented claims."
category: education
tags: [career, resume, interview-prep, system-design, portfolio, education, devops]
models: [sonnet, opus, gpt-6, gemini-3, glm-5]
version: 1.1.0
created: 2026-10-28
updated: 2026-12-13
author: ssrjkk
---

# AI Coder Career Architect

> Show what you changed, how you checked it, and what you still don't know.

## Quick Start
Pick one role, one project, and the strongest artifact you can share. Draft a bullet from action → outcome → evidence.

## When to Use
- When polishing a portfolio or replacing vague job-duty bullets.
- When preparing to defend actual architecture decisions, metrics and tradeoffs in an interview.

## Best Practices
- Give the baseline, sampling conditions, source and your contribution. Do not invent metrics. Evidence can be qualitative when trustworthy measurements are unavailable.
- Prefer a reproducible small demo to a decorative stack list. Passing CI or having a Dockerfile is not proof of production readiness.
- Define SLO, peak shape, and failure requirements before choosing storage/redundancy. State RTO as recovery time and RPO as data-loss window; prove neither without a drill.

## Dependencies
Python 3.10+ standard library. The timing CSV below is synthetic; the calculation demonstrates reviewable arithmetic, not employment evidence.

## Examples
Save both files. A truthful bullet from actual controlled measurements could say: “Reduced median local build time from 12.0 s to 9.0 s across five comparable runs by reusing existing build outputs.” If the mechanism was not actually tested, omit it.

`timings.csv`

```csv
baseline_s,comparison_s
10,8
11,8
12,9
13,10
14,10
```

`summarize.py`

```python
import csv
import math
from pathlib import Path
from statistics import median

with Path("timings.csv").open(encoding="utf-8", newline="") as file:
    rows = list(csv.DictReader(file))
if len(rows) < 5:
    raise SystemExit("At least five comparable runs are required for this fixture")
baseline = [float(row["baseline_s"]) for row in rows]
comparison = [float(row["comparison_s"]) for row in rows]
if any(not math.isfinite(sample) or sample <= 0 for sample in baseline + comparison):
    raise SystemExit("Timings must be finite and positive")

before, after = median(baseline), median(comparison)
reduction = (before - after) / before * 100
print(f"n/group={len(rows)}; {before:.1f} s -> {after:.1f} s; reduction={reduction:.1f}%")
```

## Step-by-Step
1. Document environment and controls for comparable runs, then record raw samples.
2. Recompute the claim; preserve caveats and label synthetic examples.
3. For interview prep, choose requirements, size a bottleneck, discuss alternatives, and say how to test recovery.

```bash
python3 summarize.py
```

## Validation
Synthetic fixture: five runs per group, medians 12.0 s and 9.0 s, 25.0% relative reduction. For a real portfolio, attach raw data or reproducible logs. Don't promise an ATS score or infer an SLO from local timings.

## Troubleshooting
If a reviewer can't reconstruct the metric or your individual contribution, use a smaller, verifiable claim. Avoid including confidential logs, customer data or internal dashboard URLs in public artefacts.

[Yale accomplishment statements](https://ocs.yale.edu/resources/writing-impactful-resume-bullets/) · [Python median](https://docs.python.org/3/library/statistics.html#statistics.median) · [NIST contingency planning](https://csrc.nist.gov/pubs/sp/800/34/r1/upd1/final)
