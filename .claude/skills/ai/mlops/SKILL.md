---
name: mlops
description: "Operate machine learning in production: experiment tracking, pipelines, model registry, serving, monitoring, and CI/CD for ML. Use for ML lifecycle."
category: ai
tags: [mlops, machine-learning, pipelines, model-registry, serving, monitoring, ml]
models: [sonnet, opus, gpt-6, gemini-3, glm-5]
version: "1.1.0"
created: 2026-09-26
updated: 2026-12-13
author: ssrjkk
---
# MLOps

Promote a verified model artifact, not whichever run finished most recently. Separate evaluation, registry metadata, rollout, and service monitoring.

## Quick Start

Use `mlflow-skinny==3.18.1` plus `sqlalchemy` and `alembic` for the optional local registry exercise. The example uses a temporary SQLite database and synthetic metadata; it starts no tracking server and does not load or execute a model.

## When to Use

- Use tracking and versioned artifacts when models are evaluated or shipped repeatedly.
- Add full pipelines and automated promotion only when their reproducibility and operational value justify maintaining them.
- Keep deployment credentials apart from training and prefer a verifiable, immutable version for rollout.

## Step-by-Step

1. Record the source code, dataset snapshot and split, runtime/dependencies, seed, environment and artifact checksum. A seed alone is not reproducibility.
2. Predeclare promotion criteria: schema and preprocessing parity, required metrics/slices, serving limits, and comparable evaluation data.
3. Register the resulting artifact and signature. In MLflow use a version alias (e.g. `champion`) or pin the immutable version; do not use deprecated model stages for a new system.
4. Rehearse rollback and downstream configuration first. Move an alias only after checks; canary the exact artifact on the serving environment and verify the version actually loaded.
5. Monitor feature quality, drift, service health and delayed labels separately. Drift may be an investigation signal, not proof of accuracy loss or a retraining trigger by itself.

## Examples

Save the first block as `gate.py`. These scalar checks show the decision boundary only; real applications also need model-specific slices and service tests.

```python
# gate.py
from math import isfinite


def approves(metric: float | None, schema_matches: bool) -> bool:
    return bool(schema_matches and metric is not None and isfinite(metric) and 0.85 <= metric <= 1.0)


assert approves(0.90, True)
assert not approves(None, True)
assert not approves(float("nan"), True)
assert not approves(float("inf"), True)
assert not approves(0.90, False)
```

With the optional dependencies installed, save as `registry_lab.py` and run `MLFLOW_DISABLE_TELEMETRY=true python registry_lab.py`. The `source` fields point to local synthetic files, not loadable MLflow model artifacts. The example performs real registry API operations on SQLite.

```python
# registry_lab.py
from pathlib import Path
from tempfile import TemporaryDirectory

from mlflow import MlflowClient

from gate import approves

with TemporaryDirectory() as directory:
    root = Path(directory)
    uri = f"sqlite:///{root / 'registry.db'}"
    client = MlflowClient(tracking_uri=uri, registry_uri=uri)
    name = "sample"
    client.create_registered_model(name)
    first, second = root / "first.txt", root / "second.txt"
    first.write_text("synthetic artifact v1", encoding="utf-8")
    second.write_text("synthetic artifact v2", encoding="utf-8")
    old = client.create_model_version(name, source=first.as_uri())
    candidate = client.create_model_version(name, source=second.as_uri())

    client.set_registered_model_alias(name, "champion", old.version)
    assert not approves(0.79, True)
    assert client.get_model_version_by_alias(name, "champion").version == old.version
    if approves(0.90, True):
        client.set_registered_model_alias(name, "champion", candidate.version)
    assert client.get_model_version_by_alias(name, "champion").version == candidate.version

    client.set_registered_model_alias(name, "champion", old.version)
    assert client.get_model_version_by_alias(name, "champion").version == old.version
    assert client.get_model_version(name, candidate.version).source == second.as_uri()
```

## Validation

- A candidate with a missing or nonfinite required metric or a mismatched schema cannot be promoted by the example gate.
- The registry fixture points `champion` at the approved candidate, then restores the prior version; both versions remain addressable.
- Before release, verify signature and preprocessing on a pinned candidate, then shadow or canary it. Compare requests and failures with a control; confirm the serving layer has loaded the rollback target.

## Troubleshooting

- Training/serving mismatch: compare schema and preprocessing inputs and outputs on the same golden samples, including column order and missing data.
- Alias was changed but traffic still hits the old model: check serving reload behavior and the immutable version exposed in operational telemetry.
- Drift alert without current labels: investigate data collection, freshness or upstream schema changes before replacing the model.

## References

- [MLflow model registry workflow](https://www.mlflow.org/docs/latest/ml/model-registry/workflow/)
- [MLflow model signatures](https://mlflow.org/docs/latest/ml/model/signatures/)
