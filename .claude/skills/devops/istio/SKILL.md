---
name: istio
description: "Configure Istio routing and verify that canary routes refer to the expected Service and DestinationRule subsets."
category: devops
tags: [istio, service-mesh, kubernetes, mTLS, traffic-routing, observability]
models: [sonnet, opus, gpt-6, gemini-3, glm-5]
version: 1.0.0
created: 2026-09-29
updated: 2026-09-29
author: ssrjkk
---
# Istio Traffic Routing

## When to Use

Use mesh routing when you need service-to-service policy or a measured canary. First verify the Kubernetes Service and version labels without mesh features.

## Quick Start

Save as `reports.yaml`. The sample assumes a demo namespace, a reports Service and ready matching pods with version labels. Offline analysis of these two resources alone can warn about the omitted Service; use an approved complete fixture for semantic analysis.

## Examples

<!-- devops-contract-smoke -->
```yaml
apiVersion: networking.istio.io/v1
kind: DestinationRule
metadata:
  name: reports
  namespace: demo
spec:
  host: reports.demo.svc.cluster.local
  subsets:
    - name: stable
      labels:
        version: stable
    - name: candidate
      labels:
        version: candidate
---
apiVersion: networking.istio.io/v1
kind: VirtualService
metadata:
  name: reports
  namespace: demo
spec:
  hosts:
    - reports.demo.svc.cluster.local
  http:
    - route:
        - destination:
            host: reports.demo.svc.cluster.local
            subset: stable
          weight: 90
        - destination:
            host: reports.demo.svc.cluster.local
            subset: candidate
          weight: 10
```

```bash
istioctl analyze --use-kube=false reports.yaml
```

## Step-by-Step

Use the same fully qualified host for both routing policy and subset definition. Read the supported API versions for your installed mesh. Combine telemetry and enough sample requests before comparing 90/10 outcomes; weights are not per-client guarantees.

## Validation

Check host/subset equality, version labels and weights totaling 100. In a disposable mesh, confirm both subsets have ready endpoints and compare measured split with the configuration; a selector match alone is not delivery proof.

## Limits and Troubleshooting

The fixture does not configure authorization or mTLS and does not validate live routing. Roll back routing independently from pod rollout as appropriate. Avoid stacking retries across layers; measure effects and align timeout budgets.

## References

- [VirtualService](https://istio.io/latest/docs/reference/config/networking/virtual-service/)
- [DestinationRule](https://istio.io/latest/docs/reference/config/networking/destination-rule/)
- [Istio analyze](https://istio.io/latest/docs/ops/diagnostic-tools/istioctl-analyze/)
