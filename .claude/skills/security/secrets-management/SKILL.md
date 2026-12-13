---
name: secrets-management
description: "Handle credentials with scoped identities, verifiable rotation, and redaction-aware configuration."
category: security
tags: [secrets, vault, env-vars, rotation, scanning, credentials]
models: [sonnet, opus, gpt-6, gemini-3, glm-5]
version: 1.1.0
created: 2026-09-29
updated: 2026-12-13
author: ssrjkk
---
# Secrets Management

## When to Use

- Introduce or review API keys, service credentials or deployment identity.
- This example validates only configuration presence; it never touches a live secret.

## Dependencies

```bash
python --version
```

## Quick Start

Save as `demo.py` and use the command below.

```python
from collections.abc import Mapping

def read_required_secret(settings: Mapping[str, str], name: str) -> str:
    value = settings.get(name)
    if value is None or not value.strip():
        raise RuntimeError(f"Required configuration is missing: {name}")
    return value

# Test fixtures only; never log the returned value.
key_name = "REPORTS_SERVICE_TOKEN"
fixture = "fixture-only"
assert read_required_secret({key_name: fixture}, key_name) == fixture
for settings in ({}, {key_name: " "}):
    try:
        read_required_secret(settings, key_name)
    except RuntimeError as error:
        assert str(error) == f"Required configuration is missing: {key_name}"
    else:
        raise AssertionError("Missing configuration should stop startup")
print("Secret configuration contract OK")
```

```bash
python demo.py
```

## Examples

```text
Inventory fields: owner, service, scope, environment, expiry, rotation process, last verification.
Record a secret identifier, never its value.
```

## Step-by-Step

1. Prefer managed workload identity and short-lived credentials when supported. Otherwise use the approved secret store with per-service least privilege and environment separation.
2. Choose how to inject runtime values based on platform threat model; environment variables are a delivery path, not a vault. Avoid source files, frontend bundles, images, command-line arguments and logs for secret values.
3. Plan rotation: provision replacement, switch consumers, verify operations, then revoke the previous credential when safe. If compromise is suspected, follow incident response without waiting for routine rotation.
4. Add secret scanning and redaction. Alert on access or lifecycle metadata, not secret values. Avoid exposing material through error serialization or telemetry.
5. In CI, constrain federated trust to intended repos, refs/environments, audiences and permissions. Do not use a permissive shared deployment identity.

## Validation

- The demo tests present, missing and blank configuration. Output contains only the contract result.
- Verify real service access, expiry and revocation with approved staging fixtures. No vault, CI identity or rotation runs here.

## Troubleshooting

- Startup fails due to missing configuration: verify the secret identifier and workload identity permission, never print the value.
- Rotation stalls: identify each consumer, check effective credential version with metadata, and follow the rollback or emergency revocation policy.

## Primary Sources

- [OWASP Secrets Management Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Secrets_Management_Cheat_Sheet.html)
- [GitHub Actions: OIDC](https://docs.github.com/en/actions/concepts/security/openid-connect)
