---
name: hipaa-compliance
description: "Implement HIPAA compliance in healthcare software: PHI protection, access controls, audit logging, encryption, and breach notification. Use for health IT security."
category: healthcare
tags: [hipaa, compliance, healthcare, security, phi, encryption, audit, access-control]
models: [sonnet, opus, gpt-6, gemini-3, glm-5]
version: "1.1.0"
created: 2026-09-29
updated: 2026-12-13
author: ssrjkk
---
# HIPAA: Engineering Controls and Evidence

Use this as a technical planning and testing aid, not a legal assessment or a compliance certificate. HIPAA applicability depends on the organization's role, relationships and data flows. The example uses only invented identifiers and contains no health information.

## Quick Start

Start with a data flow and the HHS rules relevant to the organization. Identify which systems and vendors handle ePHI, who may access it, and how access and decisions are reviewed. Confirm scope with the responsible privacy and security teams.

## When to Use

- Use for planning safeguards around electronic protected health information (ePHI) and reviewing engineering evidence.
- Use the local example to test a resource-scoped decision and verify metadata-only audit event construction, not to validate a monitoring or incident workflow.

## Step-by-Step

1. Inventory systems including logs, traces, exports, backups and service providers. Identify entities and agreements with the appropriate privacy team.
2. Document risk analysis and assign owners for safeguards: identity and resource-specific access; encryption and key management; recovery and review. Avoid prescribing universal cipher, rotation, timeout or review intervals from a generic code sample.
3. Apply minimum necessary where applicable. HHS defines exceptions, including certain disclosures and requests for treatment; do not implement exemptions or legal determinations as a simplistic role bypass.
4. Protect audit records, restrict access and define review, retention and incident escalation. Distinguish security signals from legal breach determinations and route actual incidents to the organization's process.
5. Do not treat hashing or masking identifiers as equivalent to HIPAA de-identification. Review HHS's two methods: Expert Determination and Safe Harbor with its conditions.

## Examples

Save as `audit_policy.py` and `check_policy.py`. An authenticated upstream policy would populate grants in a real app. This local fixture records only generic decision fields; production audit design needs separately protected attribution and review. Do not substitute it for actual audit logging.

```python
# audit_policy.py
from dataclasses import dataclass


@dataclass(frozen=True)
class AuditDecision:
    operation: str
    allowed: bool
    reason: str


def decide(operation: str, resource: str, grants: frozenset[str]) -> AuditDecision:
    if operation != "read":
        return AuditDecision("unsupported", False, "unsupported-operation")
    if resource not in grants:
        return AuditDecision("read", False, "not-assigned")
    return AuditDecision("read", True, "assigned")
```

```python
# check_policy.py
from dataclasses import asdict
from audit_policy import decide

grants = frozenset({"synthetic-a"})
assert asdict(decide("read", "synthetic-a", grants)) == {
    "operation": "read", "allowed": True, "reason": "assigned",
}
assert decide("read", "synthetic-b", grants).reason == "not-assigned"
assert not decide("read", "synthetic-b", grants).allowed
assert not decide("write", "synthetic-a", grants).allowed
assert not decide("read", "synthetic-a", frozenset()).allowed
```

## Validation

- Run `python check_policy.py`. The allowed operation passes, while an unassigned resource or different action does not. The event excludes identifiers and free text.
- Also review rejected and successful accesses, revocation, orphaned grants, log visibility, recovery, and notification procedures in the actual deployment. Passing unit tests is not a compliance finding.

## Troubleshooting

- ACL is role-only: check record, context, action and the authenticated relationship rather than allowing every object of the same type.
- Downstream logs include source payloads: review reverse proxy, tracing, crash reports and vendors, not solely application logging.
- An alert fires: preserve evidence and escalate for authorized investigation. The alert alone does not establish a breach.

## References

- [HHS: Security Rule summary](https://www.hhs.gov/hipaa/for-professionals/security/laws-regulations/index.html)
- [HHS: minimum necessary requirement](https://www.hhs.gov/hipaa/for-professionals/privacy/guidance/minimum-necessary-requirement/index.html)
- [HHS: de-identification methods](https://www.hhs.gov/hipaa/for-professionals/special-topics/de-identification/index.html)
- [HHS: Breach Notification Rule](https://www.hhs.gov/hipaa/for-professionals/breach-notification/index.html)
