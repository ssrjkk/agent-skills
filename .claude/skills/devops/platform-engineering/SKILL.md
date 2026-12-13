---
name: platform-engineering
description: "Platform engineering with Backstage/Port"
category: devops
tags: [platform-engineering, backstage, port, developer-portal, internal-developer-platform]
models: [sonnet, opus, gpt-6, gemini-3, glm-5]
version: 1.0.0
created: 2026-05-14
updated: 2026-09-29
---
# Platform Engineering

> Make the paved road self-service, owned and independently verifiable.

## Quick Start

Save the complete Python block below as `demo.py` and run it. The fixture uses only synthetic data.

```bash
python3 -I -S demo.py
```

## When to Use

- Use when teams repeatedly solve the same delivery, discovery or ownership problems.
- A portal is optional; start with a working developer flow and explicit ownership.

## Best Practices

- Offer a supported default and a documented opt-out. Treat templates as versioned products.
- Make ownership routable at incident time. Catalog metadata is descriptive, not authentication or authorization.
- Do not make success equal adoption alone; measure time to first successful change and support burden.

## Dependencies

Python 3.11+ and its standard library; no downloads, credentials, or network.

## Examples

```python
TEAM = {"group:default/delivery", "group:default/payments"}

def problems(entity: dict[str, object]) -> list[str]:
    spec = entity.get("spec")
    if entity.get("kind") != "Component" or not isinstance(spec, dict):
        return ["expected Component/spec"]
    failures = []
    owner = spec.get("owner")
    if not isinstance(owner, str) or owner not in TEAM:
        failures.append("unknown owner")
    if spec.get("lifecycle") not in ("experimental", "production", "deprecated"):
        failures.append("unknown lifecycle")
    return failures

assert problems({"kind": "Component", "spec": {
    "owner": "group:default/payments", "lifecycle": "production",
}}) == []
assert problems({"kind": "Component", "spec": {
    "owner": "group:default/ghost", "lifecycle": "prodution",
}}) == ["unknown owner", "unknown lifecycle"]
assert problems({"kind": "Component", "spec": []}) == ["expected Component/spec"]
print("platform catalog contract: PASS")
```

## Step-by-Step

1. Interview two teams and choose one recurring workflow.
2. Write a contract with ownership, lifecycle, docs and a validation step; pilot before onboarding more teams.
3. For Backstage, validate against its descriptor and namespace rules as well as your local policies.
4. Document upgrades and handoff; test a failure and a recovery from a fresh checkout.

## Validation

- The example is a local catalog contract, not full Backstage validation or group authorization. Unknown owners and lifecycle typos fail.

## Troubleshooting

- If developers avoid the golden path, observe a real onboarding or migration before adding more mandatory portal fields.

## Native Backstage catalog descriptor

This descriptor requires the owning Group to exist in the target catalog.

```yaml
apiVersion: backstage.io/v1alpha1
kind: Component
metadata:
  name: demo-service
spec:
  type: service
  lifecycle: production
  owner: group:default/payments
```

## Resources

- [CNCF: Platforms white paper](https://tag-app-delivery.cncf.io/whitepapers/platforms/)
- [Backstage: Catalog descriptor format](https://backstage.io/docs/features/software-catalog/descriptor-format/)
