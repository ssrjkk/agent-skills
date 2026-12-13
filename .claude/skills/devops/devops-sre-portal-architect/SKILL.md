---
name: devops-sre-portal-architect
description: "Design an evidence-driven bilingual DevOps/SRE curriculum and validate stage IDs, prerequisite order and assessment requirements."
category: devops
tags: [devops, sre, platform-engineering, roadmaps, kubernetes, chaos-engineering, ai-infra]
models: [sonnet, opus, gpt-6, gemini-3, glm-5]
version: 1.0.0
created: 2026-10-28
updated: 2026-10-28
author: ssrjkk
---
# DevOps & SRE Learning Portal

## When to Use

Use a curriculum validator when publishing translations or changing prerequisites. Stable machine IDs, explicit prerequisites and observable evidence matter more than a stage count or promises of job readiness.

## Quick Start

Save the Python fixture as `validate_track.py`. Create the synthetic track using the command below; Python 3.11+ is enough. Labs in an actual portal should run on disposable environments with explicit teardown directions.

## Examples

<!-- devops-contract-smoke -->
```python
import json
import sys
from pathlib import Path


def validate(data):
    errors = []
    baseline = None
    for locale in ("en", "ru"):
        seen = []
        stages = data.get(locale, [])
        for stage in stages:
            slug = stage["id"]
            if slug in seen:
                errors.append(f"{locale}: duplicate stage {slug}")
            for prerequisite in stage["requires"]:
                if prerequisite not in seen:
                    errors.append(f"{locale}: {slug} has unresolved prerequisite {prerequisite}")
            if not stage["proof"].strip():
                errors.append(f"{locale}: {slug} has no evidence requirement")
            seen.append(slug)
        if not seen:
            errors.append(f"{locale}: no stages")
        edges = [(stage["id"], tuple(sorted(stage["requires"]))) for stage in stages]
        if baseline is None:
            baseline = edges
        elif edges != baseline:
            errors.append("locale stage IDs or prerequisites differ")
    return errors


if __name__ == "__main__":
    track = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    problems = validate(track)
    print("\n".join(problems) if problems else "OK")
    raise SystemExit(bool(problems))
```

```bash
cat > track.json <<'JSON'
{
  "en": [
    {"id":"probes","requires":[],"proof":"Submit probe output"},
    {"id":"incident","requires":["probes"],"proof":"Submit a timeline and one corrective action"}
  ],
  "ru": [
    {"id":"probes","requires":[],"proof":"Сдайте вывод пробы"},
    {"id":"incident","requires":["probes"],"proof":"Сдайте хронологию и одно исправление"}
  ]
}
JSON
python validate_track.py track.json
```

## Step-by-Step

For every stage, explain the objective, prerequisite, expected artifact, pass/fail rubric, common failure, cleanup and an official reading. Have bilingual reviewers compare meaning, not just labels. For incidents, assess evidence and a corrective action rather than memorized command sequences.

## Validation

Expect `OK` on this fixture. Rename a stage in one locale, move a prerequisite after its dependent stage or remove the evidence description and expect exit 1. An assessment reviewer should also reproduce a learner submission against the rubric.

## Limits and Troubleshooting

This checks stage order and metadata, not actual learning outcomes, source availability, complete translation or operational readiness. Treat rubric coverage, link checks and lab runs as separate quality gates. Do not run incident drills against production systems by default.

## References

- [Google SRE workbook: postmortems](https://sre.google/workbook/postmortem-culture/)
- [Kubernetes tasks](https://kubernetes.io/docs/tasks/)
