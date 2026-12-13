---
name: api-security
description: "Harden APIs with explicit authorization, bounded input and resource use, and observable policy decisions."
category: security
tags: [api-security, authentication, authorization, rate-limiting, validation]
models: [sonnet, opus, gpt-6, gemini-3, glm-5]
version: 1.1.0
created: 2026-09-29
updated: 2026-12-13
author: ssrjkk
---
# API Security

## When to Use

- Use for permission boundaries, public endpoint contracts, or reviews of API changes.
- The demo assumes a server-created identity and exercises pure application policy. It does not implement HTTP or authentication.

## Dependencies

```bash
python --version
```

## Quick Start

Save as `demo.py` and use the command below.

```python
from dataclasses import dataclass

@dataclass(frozen=True)
class Principal:
    tenant_id: str
    scopes: frozenset[str]

def find_report(principal: Principal, report_id: str) -> tuple[int, str]:
    records = {("north", "weekly"): "North weekly report"}
    if "reports:read" not in principal.scopes:
        return 403, "Permission required"
    title = records.get((principal.tenant_id, report_id))
    if title is None:
        return 404, "Report not found"
    return 200, title

reader = Principal("north", frozenset({"reports:read"}))
viewer = Principal("north", frozenset())
assert find_report(reader, "weekly") == (200, "North weekly report")
assert find_report(reader, "unpublished") == (404, "Report not found")
assert find_report(viewer, "weekly") == (403, "Permission required")
print("API authorization policy OK")
```

```bash
python demo.py
```

## Examples

```text
HTTP boundary: authenticate -> parse and bound input -> authorize -> query in trusted scope.
Expected route policy: valid read 200; missing permission 403; absent report 404.
```

## Step-by-Step

1. Derive the principal, tenant, and scopes from trusted server-side authentication, never a claimed tenant in request data.
2. Enforce action and object-level access on every path, including alternate reads, writes, and batch operations. Keep database queries scoped.
3. Define explicit schemas and size limits for requests, pagination, and query cost. Set quotas and timeouts with the owner of each expensive operation.
4. Define HTTP errors and audit denied decisions without logging credentials or sensitive payloads. Separate authentication failure (typically 401) from an authenticated authorization decision.
5. Review controllers and storage together. Route tests must exercise the same auth middleware and storage predicates as production.

## Validation

- Offline demo checks a normal query, absent resource, and permission policy for a known authenticated role.
- Separately verify auth middleware, tenant isolation across actual storage, consistent HTTP responses, limits, and safe logs before release.

## Troubleshooting

- Inconsistent exceptions: centralize policy decisions and preserve cause in private logs without returning sensitive details.
- Repeated false quota warnings: compare request cost and tenant/user limits before retuning budgets.

## Primary Sources

- [OWASP API Security Top 10 (2023)](https://owasp.org/API-Security/editions/2023/en/0x11-t10/)
- [OWASP Authorization Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Authorization_Cheat_Sheet.html)
- [HTTP semantics](https://www.rfc-editor.org/rfc/rfc9110.html)
