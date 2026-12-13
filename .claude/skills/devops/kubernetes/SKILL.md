---
name: kubernetes
description: "Deploy and review Kubernetes workloads with explicit probe, selector, resource, and staging checks."
category: devops
tags: [kubernetes, k8s, containers, orchestration, deployment, gitops, helm]
models: [sonnet, opus, gpt-6, gemini-3, glm-5]
version: 1.1.0
created: 2026-09-20
updated: 2026-12-13
author: ssrjkk
---
# Kubernetes workload operation

## When to Use

Deploying and verifying application workloads. The local check reads a manifest only; use your own staging context for API and runtime checks.

## Dependencies

```bash
python --version
```

## Quick Start

Save as `deployment.json`. Validate JSON with `python -m json.tool deployment.json`. The example uses a static nginx index for both probes, not a real business dependency check.

```json
{
  "apiVersion": "apps/v1",
  "kind": "Deployment",
  "metadata": {"name": "status-page"},
  "spec": {
    "replicas": 1,
    "selector": {"matchLabels": {"app": "status-page"}},
    "template": {
      "metadata": {"labels": {"app": "status-page"}},
      "spec": {
        "automountServiceAccountToken": false,
        "containers": [{
          "name": "status",
          "image": "nginx:1.30.0",
          "ports": [{"name": "http", "containerPort": 80}],
          "startupProbe": {"httpGet": {"path": "/", "port": "http"}, "periodSeconds": 2, "failureThreshold": 30},
          "readinessProbe": {"httpGet": {"path": "/", "port": "http"}, "periodSeconds": 5},
          "resources": {"requests": {"cpu": "25m", "memory": "32Mi"}, "limits": {"memory": "128Mi"}}
        }]
      }
    }
  }
}
```

## Examples

```text
Startup: delay other probes until initial success.
Readiness: control whether a Pod receives new Service traffic.
Liveness: restart when the process cannot make progress; not included here.
```

## Step-by-Step

1. Choose Deployment for a replaceable stateless workload and a controller appropriate to other cases. Match selectors to labels and set resources from measurements.
2. Choose a startup probe for slow starts and a readiness check that represents serving traffic. Do not make liveness depend on unrelated remote outages.
3. Apply least privilege, disable unused service credentials, and verify network policy enforcement and secret handling.
4. Review the context and namespace first, then use server-side dry run to validate admission in an approved staging context. Observe rollout status, endpoints and application metrics after delivery.

## Validation

The offline check verifies JSON, selector/labels, probe port reference and expected startup/readiness shapes only. No API server, image, Service or rollout tested.

## Troubleshooting

Ready replicas are zero: inspect Pod events, probe status and EndpointSlices. Separate failed scheduling, failed initialization and probe rejection.

## Primary Sources

- [Kubernetes probe semantics](https://kubernetes.io/docs/tasks/configure-pod-container/configure-liveness-readiness-startup-probes/)
- [Deployment and Pod selectors](https://kubernetes.io/docs/concepts/workloads/controllers/deployment/)
- [Server-side dry run](https://kubernetes.io/docs/reference/using-api/api-concepts/#dry-run)
