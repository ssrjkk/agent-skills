---
name: cloud-native-ai
description: "Design Kubernetes inference serving and validate a minimal deployment and readiness contract before benchmarking models or GPUs."
category: devops
tags: [cloud-native, ai, kubernetes, inference, deployment]
models: [sonnet, opus, gpt-6, gemini-3, glm-5]
version: 1.0.0
created: 2026-05-14
updated: 2026-09-29
---
# Cloud-Native AI Serving

## When to Use

Choose Kubernetes inference serving when you need predictable rollout, resource placement and observable capacity. The synthetic HTTP server below is a control for manifests and probes, not an inference engine.

## Quick Start

Save as `inference-fixture.yaml`. Use server-side dry-run only on an approved development cluster. The sample needs no GPU, repository model, credential or external endpoint.

## Examples

<!-- devops-contract-smoke -->
```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: inference-fixture
spec:
  replicas: 1
  selector:
    matchLabels:
      app: inference-fixture
  template:
    metadata:
      labels:
        app: inference-fixture
    spec:
      containers:
        - name: http
          image: python:3.12-slim
          command: ["python", "-m", "http.server", "8080", "--bind", "0.0.0.0", "--directory", "/tmp"]
          ports:
            - name: http
              containerPort: 8080
          readinessProbe:
            httpGet:
              path: /
              port: http
          resources:
            requests:
              cpu: 50m
              memory: 32Mi
---
apiVersion: v1
kind: Service
metadata:
  name: inference-fixture
spec:
  selector:
    app: inference-fixture
  ports:
    - port: 8080
      targetPort: http
```

```bash
kubectl apply --dry-run=server -f inference-fixture.yaml
```

## Step-by-Step

Separate startup, readiness and liveness semantics: readiness gates service traffic; it is not automatic capacity control. For real inference use a model-aware readiness endpoint after weights and warm-up, then measure error rate, queue time, tokens/s and tail latency under representative workloads.

## Validation

Check selector equality, named target port and readiness path; in a disposable namespace validate rollout and observe endpoint membership before sending test traffic. Start GPU work only after confirming compatible drivers, device plugin and extended resource names. An `nvidia.com/gpu` request is not a universal scheduling setup.

## Limits and Troubleshooting

The sample cannot establish production readiness, HA, GPU availability, autoscaling or SLA. For rollout gates use measured quality and latency, version model/tokenizer and image together, and rehearse rollback; request/limit choices are workload-specific.

## References

- [Kubernetes probes](https://kubernetes.io/docs/concepts/configuration/liveness-readiness-startup-probes/)
- [GPU scheduling](https://kubernetes.io/docs/tasks/manage-gpus/scheduling-gpus/)
- [Deployments](https://kubernetes.io/docs/concepts/workloads/controllers/deployment/)
