---
name: argocd
description: "Deploy applications on Kubernetes with Argo CD: GitOps, applications, sync policies, health checks, and rollbacks. Use for declarative deployments."
category: devops
tags: [argocd, gitops, kubernetes, deployments, sync, rollback]
models: [sonnet, opus, gpt-6, gemini-3, glm-5]
version: 1.0.0
created: 2026-09-29
updated: 2026-09-29
author: ssrjkk
---
# Argo CD

> Introduce reconciliation deliberately and verify how you intend to recover.

## Quick Start

Save the complete Python block below as `demo.py` and run it. The fixture uses only synthetic data.

```bash
python3 -I -S demo.py
```

## When to Use

- Use when a controller should reconcile versioned Kubernetes desired state.
- Start with manual sync for critical or migration-heavy applications.

## Best Practices

- Pin the version of Argo CD and inspect its install manifests; do not apply an unreviewed moving stable URL.
- Automated sync, pruning and self-healing are separate decisions; allowEmpty should be explicit and conservative.
- Restrict AppProject sources, namespaces and kinds; inspect the rendered resource list before authorizing prune.

## Dependencies

Python 3.11+ and its standard library; no downloads, credentials, or network.

## Examples

```python
def preview(
    desired: set[str], tracked_live: set[str], *, prune: bool = False,
    allow_empty: bool = False,
) -> dict[str, list[str]]:
    stale = tracked_live - desired
    if prune and stale and not desired and not allow_empty:
        raise ValueError("refusing an empty desired inventory")
    return {
        "add": sorted(desired - tracked_live),
        "stale": sorted(stale),
        "delete": sorted(stale) if prune else [],
    }

tracked = {"Deployment/web", "ConfigMap/old"}
want = {"Deployment/web", "Service/web"}
assert preview(want, tracked) == {
    "add": ["Service/web"], "stale": ["ConfigMap/old"], "delete": [],
}
assert preview(want, tracked, prune=True)["delete"] == ["ConfigMap/old"]
assert preview(set(), tracked)["delete"] == []
try:
    preview(set(), tracked, prune=True)
except ValueError:
    pass
else:
    raise AssertionError("dangerous empty desired state was accepted")
print("GitOps inventory preview: PASS")
```

## Step-by-Step

1. Register a restricted project and namespace; pin a reviewed revision for the first rehearsal.
2. Compare desired against live resources and inspect additions, updates and removals. Sync manually before enabling automation.
3. Separate synced status from health; verify the workload and its dependencies after sync.
4. Prefer a reviewed Git revert under automated sync; Argo CD rollback is not available while automated sync is enabled.

## Validation

- The fixture previews tracked ID differences only. It verifies no deletions by default, explicit prune intent and a guard for empty desired state.
- It does not implement Argo's controller, resource ownership/adoption, wave ordering, cascading deletion or health.

## Troubleshooting

- A manual edit reverting unexpectedly may be self-heal; review the Git source and controller events rather than repeatedly editing live state.

## Native Application sync policy

This partial Application spec leaves automated sync off with supported Argo CD versions. Switch to automated mode only after reviewing the specific prune/self-heal policy.

```yaml
spec:
  syncPolicy:
    automated:
      enabled: false
      prune: false
      selfHeal: false
      allowEmpty: false
```

## Resources

- [Argo CD: Automated sync policy](https://argo-cd.readthedocs.io/en/stable/user-guide/auto_sync/)
- [Argo CD: Projects](https://argo-cd.readthedocs.io/en/stable/user-guide/projects/)
