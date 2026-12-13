---
name: ci-cd-gitops-iac
description: "Builds secure CI/CD pipelines (GitHub Actions, GitLab CI, Dagger Go SDK, rootless BuildKit/Kaniko), OIDC tokenless cloud auth, OpenTofu/Terraform with Terragrunt, Supply Chain security (SBOM, Cosign, Kyverno), and ArgoCD GitOps with Canary rollouts. Use for end-to-end delivery automation."
category: devops
tags: [ci-cd, gitops, argocd, opentofu, terraform, dagger, oidc, devsecops]
models: [sonnet, opus, gpt-6, gemini-3, glm-5]
version: 1.0.0
created: 2026-10-28
updated: 2026-10-28
author: ssrjkk
---
# CI/CD, GitOps and IaC

> Separate validation, reviewable infrastructure changes and environment promotion.

## Quick Start

Save the complete Python block below as `demo.py` and run it. The fixture uses only synthetic data.

```bash
python3 -I -S demo.py
```

## When to Use

- Use when a pipeline builds immutable artifacts and infrastructure changes need an auditable gate.
- Do not make every pull request an infrastructure apply.

## Best Practices

- For Terraform, initialize validation without the backend in a clean workspace. A plan against real state is a different operation that needs a scoped identity.
- Separate an unprivileged build/test job from protected promotion; pin third-party actions by full commit SHA and application images by digest.
- Saved plans and state may contain sensitive values. Keep scoped storage and short retention; do not attach raw plans, plan JSON or state to public logs.

## Dependencies

Python 3.11+ and its standard library; no downloads, credentials, or network.

## Examples

```python
import json

KNOWN = {
    ("no-op",), ("create",), ("read",), ("update",), ("delete",),
    ("delete", "create"), ("create", "delete"),
}

def deletions(raw: str) -> list[str]:
    plan = json.loads(raw)
    if not isinstance(plan, dict) or not isinstance(plan.get("resource_changes"), list):
        raise ValueError("explicit resource_changes list required")
    flagged = set()
    for item in plan["resource_changes"]:
        if not isinstance(item, dict) or not isinstance(item.get("address"), str):
            raise ValueError("invalid resource address")
        change = item.get("change")
        actions = change.get("actions") if isinstance(change, dict) else None
        if not isinstance(actions, list) or not all(isinstance(a, str) for a in actions):
            raise ValueError("invalid action sequence")
        if tuple(actions) not in KNOWN:
            raise ValueError("unrecognized action sequence; require manual review")
        if "delete" in actions:
            flagged.add(item["address"])
    return sorted(flagged)

def fixture(*actions: list[str]) -> str:
    return json.dumps({"resource_changes": [
        {"address": f"demo.{i}", "change": {"actions": a}} for i, a in enumerate(actions)
    ]})

assert deletions(fixture(["create"], ["update"])) == []
assert deletions(fixture(["read"], ["delete", "create"], ["create", "delete"], ["delete"])) == [
    "demo.1", "demo.2", "demo.3",
]
for bad in ("{}", fixture(["unrecognized"])):
    try:
        deletions(bad)
    except ValueError:
        pass
    else:
        raise AssertionError("unknown plan shape was accepted")
print("Terraform plan removal precheck: PASS")
```

## Step-by-Step

1. Run format, backend-free init and validate, pinning the IaC CLI and committing the dependency lock file where applicable.
2. In a protected environment, form a plan against the intended workspace and state. Require review for any action that includes delete, including replacement sequences.
3. Bind approval to the exact plan, workspace and commit. Apply the approved plan through the protected workflow only; replan after drift.
4. Promote the reviewed immutable image through the GitOps source of truth; verify health and rollout gates after reconciliation.

## Validation

- The local fixture checks action tuples in synthetic Terraform JSON and identifies both forms of replacement; unknown shapes fail instead of granting a pass.
- This single rule is not a full policy engine. It cannot determine whether a create/update is safe, whether a real plan is complete, or whether an approval is valid.

## Troubleshooting

- If promotion differs from a reviewed plan, verify commit, lockfile, target workspace and the exact plan artifact; rerun review rather than silently applying a new plan.

## Native format and validation

Run only on reviewed code in a clean validation job. Init may install modules/providers; it should not read the real environment's backend.

```bash
terraform fmt -check -recursive
terraform init -backend=false -input=false
terraform validate
```

## Resources

- [HashiCorp: Plan command](https://developer.hashicorp.com/terraform/cli/commands/plan)
- [HashiCorp: JSON output format](https://developer.hashicorp.com/terraform/internals/json-format)
- [GitHub: Secure use of GitHub Actions](https://docs.github.com/en/actions/reference/security/secure-use)
