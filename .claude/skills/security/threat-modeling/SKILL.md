---
name: threat-modeling
description: "Build and lint a STRIDE threat model: assets, trust boundaries, threats with concrete mitigations or accepted risks with review dates, checked before sign-off."
category: security
tags: [security, threat-modeling, stride, architecture, risk, review, audit]
models: [sonnet, opus, gpt-6, gemini-3, glm-5]
version: 1.0.0
created: 2026-12-21
updated: 2026-12-21
author: ssrjkk
---

# Threat Modeling

> A threat model is a short, structured argument about what can go wrong at each boundary — and what you decided to do about it.

## Quick Start
1. List the assets worth protecting and the trust boundaries they cross (browser → API, API → database, provider → webhook endpoint).
2. Fill `threat-model.json` from the template: one threat per row with boundary, asset, STRIDE category, status, owner and a concrete control or an acceptance with a review date.
3. Run `python threat_model_lint.py threat-model.json`; close every finding before review, then verify mitigations in code or tests rather than trusting the table.

## When to Use
- When designing a new service, integration, payment path, admin surface or data export.
- Before a security review, penetration test, launch gate or architecture change.
- When a scary incident happened and the team wants to find similar gaps at other boundaries.
- For the decision record around a control see `engineering/adr`; for web checklist items see `security/owasp-web-security`; for LLM-specific risks see `ai/llm-guardrails`.

## Best Practices
- **Start with assets and boundaries, not attacks.** Draw the data flow: what data and capabilities exist, where they live, and every place they cross a trust boundary (user to server, service to service, third party to webhook, admin to production). Threats live on crossings.
- **Ask STRIDE at every boundary.** For each crossing run the six questions — Spoofing, Tampering, Repudiation, Information disclosure, Denial of service, Elevation of privilege — and keep only the threats that are plausible for that asset.
- **Write one concrete threat per row.** "Session cookie stolen from a shared laptop and replayed" is testable; "hacking" is not. Reference the asset and the boundary so a reader can draw the picture from the table.
- **Every threat has an owner and a decision.** Mitigated: a concrete control (mechanism, not a slogan) that exists in code, configuration or a test. Accepted: a rationale and a review date `YYYY-MM-DD`, because risk that is not revisited silently becomes forgotten. Open threats block sign-off.
- **Prefer controls that fail closed.** Default deny, least privilege, server-side validation, signed and time-bounded tokens, append-only audit logs, rate limits and per-tenant isolation; name the check that proves the control works.
- **Think like the insider and the integrator.** Add abuse cases: what can an authenticated low-privilege user do, what can a compromised third party send, what can an operator do by mistake with production tools.
- **Review the model when the system changes.** Keep it in the repository next to the code (and next to ADRs); update it in the pull request that adds a boundary, a new data store or a new integration.
- **Lint the form, verify the substance.** The validator catches missing fields, unknown boundaries or assets, invalid STRIDE categories, boundaries with no threats, uncovered STRIDE letters, open risks and accepted risks without review dates. It cannot prove the control exists — verify mitigations in tests, configuration or a penetration test.
- **Keep it small enough to use.** Ten to thirty rows for a service beats a two-hundred-row spreadsheet nobody reads; merge duplicates and retire rows that no longer apply.

## Dependencies
Python 3.10+ and no packages for the validator. A data-flow sketch (whiteboard or `design/diagram-as-code`) helps fill the boundaries.

## Examples

The six STRIDE questions to ask at every boundary:

```text
STRIDE                   question for the boundary                            typical controls
Spoofing                 can someone pretend to be another user or service?   authentication, mTLS, signed requests, short-lived tokens
Tampering                can data or code change in transit or at rest?       integrity checks, signatures, validation, immutable logs
Repudiation              can an actor deny doing something?                   audit logs with identity, timestamps, append-only storage
Information disclosure   can data leak to the wrong reader?                   least privilege, encryption, redaction, clean error messages
Denial of service        can one actor exhaust a shared resource?             rate limits, quotas, timeouts, circuit breakers, queues
Elevation of privilege   can a low-privilege actor gain more rights?          least-privilege roles, tenant isolation, re-auth for admin actions
```

A draft model for an invoice portal, `threat-model.json`, with eight problems the validator should catch:

```json
{
  "system": "Invoice portal",
  "assets": ["invoice data", "session tokens", "payment webhook secret"],
  "boundaries": [
    {"name": "browser to API"},
    {"name": "API to database"},
    {"name": "payment provider to API"},
    {"name": "admin CLI to API"}
  ],
  "threats": [
    {"id": "T1", "boundary": "browser to API", "asset": "session tokens", "stride": "Spoofing", "threat": "Stolen session cookie replayed from another device", "status": "mitigated", "mitigation": "HttpOnly, Secure, SameSite cookies and re-authentication for payouts", "owner": "platform"},
    {"id": "T2", "boundary": "browser to API", "asset": "invoice data", "stride": "Tampering", "threat": "Client edits the amount before the request", "status": "mitigated", "mitigation": "Server-side totals and optimistic locking on invoice rows", "owner": "invoices"},
    {"id": "T4", "boundary": "payment provider to API", "asset": "payment webhook secret", "stride": "Spoofing", "threat": "Forged payment webhook triggers an invoice refund", "status": "mitigated", "mitigation": "", "owner": "payments"},
    {"id": "T5", "boundary": "browser to API", "asset": "invoice data", "stride": "Denial of service", "threat": "Large export requests exhaust the API workers", "status": "open", "owner": "platform"},
    {"id": "T6", "boundary": "API to cache", "asset": "invoice data", "stride": "Information disclosure", "threat": "Cache keys leak invoice data across tenants", "status": "mitigated", "mitigation": "Tenant id in every cache key and encrypted cache payloads", "owner": "platform"},
    {"id": "T7", "boundary": "API to database", "asset": "audit log", "stride": "Tampering", "threat": "Attacker edits audit rows to hide a refund", "status": "mitigated", "mitigation": "Append-only audit table with hash chain", "owner": "platform"},
    {"id": "T8", "boundary": "API to database", "asset": "invoice data", "stride": "Phishing", "threat": "Staff are tricked into exporting all invoices", "status": "mitigated", "mitigation": "Export requires manager approval and is logged", "owner": "invoices"},
    {"id": "T9", "boundary": "payment provider to API", "asset": "invoice data", "stride": "Repudiation", "threat": "Provider denies sending a capture event", "status": "accepted", "rationale": "Provider deliver receipts are signed and kept for 90 days", "owner": "payments"}
  ]
}
```

The validator, `threat_model_lint.py`: exit code 1 lists every finding; a complete model prints `Threat model OK`.

```python
import json
import re
import sys
from pathlib import Path

STRIDE = ("Spoofing", "Tampering", "Repudiation", "Information disclosure", "Denial of service", "Elevation of privilege")
STATUSES = {"open", "mitigated", "accepted"}
DATE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
EMPTY_VALUES = {"", "tbd", "todo", "n/a", "none", "-"}


def filled(value: object) -> bool:
    return isinstance(value, str) and value.strip().lower() not in EMPTY_VALUES and len(value.strip()) >= 10


def lint(model: dict) -> list[str]:
    problems: list[str] = []
    assets = set(model.get("assets") or [])
    boundaries = [item.get("name", "") for item in model.get("boundaries") or []]
    if not assets:
        problems.append("model: add at least one asset")
    if not boundaries:
        problems.append("model: add at least one trust boundary")
    seen: set[str] = set()
    covered: set[str] = set()
    boundaries_hit: set[str] = set()
    for threat in model.get("threats") or []:
        ident = str(threat.get("id", "")).strip()
        if not ident:
            problems.append("threat: missing id")
            continue
        if ident in seen:
            problems.append(f"{ident}: duplicate id")
        seen.add(ident)
        boundary, asset, stride, status = threat.get("boundary"), threat.get("asset"), threat.get("stride"), threat.get("status")
        if boundary not in boundaries:
            problems.append(f'{ident}: unknown boundary "{boundary}"')
        else:
            boundaries_hit.add(boundary)
        if asset not in assets:
            problems.append(f'{ident}: unknown asset "{asset}"')
        if stride not in STRIDE:
            problems.append(f'{ident}: invalid stride "{stride}"')
        else:
            covered.add(stride)
        if status not in STATUSES:
            problems.append(f'{ident}: invalid status "{status}"')
        elif status == "open":
            problems.append(f"{ident}: open threat: mitigate it or accept it with a review date")
        elif status == "mitigated" and not filled(threat.get("mitigation")):
            problems.append(f"{ident}: mitigated threat needs a concrete mitigation")
        elif status == "accepted" and not (filled(threat.get("rationale")) and DATE.fullmatch(str(threat.get("review", "")))):
            problems.append(f"{ident}: accepted threat needs a rationale and a review date (YYYY-MM-DD)")
    for boundary in boundaries:
        if boundary not in boundaries_hit:
            problems.append(f'boundary-without-threats "{boundary}"')
    for stride in STRIDE:
        if stride not in covered:
            problems.append(f"missing-stride {stride}")
    return problems


if __name__ == "__main__":
    model = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    problems = lint(model)
    print("\n".join(problems) if problems else "Threat model OK")
    raise SystemExit(1 if problems else 0)
```

What the validator prints for the draft, and the fixes that make it pass:

```text
T4: mitigated threat needs a concrete mitigation
T5: open threat: mitigate it or accept it with a review date
T6: unknown boundary "API to cache"
T7: unknown asset "audit log"
T8: invalid stride "Phishing"
T9: accepted threat needs a rationale and a review date (YYYY-MM-DD)
boundary-without-threats "admin CLI to API"
missing-stride Elevation of privilege

Fix: give T4 a real control (HMAC webhook verification with timestamp tolerance);
accept T5 with a rationale and review date; move T6 under an existing boundary;
change T7 asset to "invoice data"; make T8 "Elevation of privilege"; add a review
date to T9; add one threat for "admin CLI to API". Second run: Threat model OK
```

## Step-by-Step
1. Sketch the data flow: external actors, services, stores, third parties and every trust boundary between them.
2. List the assets and what each boundary carries or controls.
3. For each boundary ask the six STRIDE questions and write the plausible threats as rows with id, boundary, asset and category.
4. For each threat choose a response: mitigate with a named control, accept with a rationale and review date, or leave it open as a tracked action with an owner.
5. Run `threat_model_lint.py`; fix unknown references, invalid categories, empty mitigations, boundaries without threats and missing STRIDE coverage.
6. Verify each mitigation where it lives: a test, configuration, infrastructure policy or a manual check; record the reference in the mitigation text.
7. Review the model with the team, commit it next to the code and update it in pull requests that add a boundary, store or integration.

## Validation
- `python threat_model_lint.py threat-model.json` exits 1 on the draft with eight findings: empty mitigation for T4, open T5, unknown boundary for T6, unknown asset for T7, invalid stride for T8, accepted T9 without a review date, the boundary `admin CLI to API` without threats and the missing `Elevation of privilege` category.
- After the listed fixes the same command exits 0 and prints `Threat model OK`; all six STRIDE categories are covered, every boundary has at least one threat and every accepted risk has a rationale and a review date.
- Duplicate threat ids, empty assets or boundaries, invalid statuses and placeholder mitigations such as `TBD` are flagged.
- The validator checks the completeness of the model, not the security of the system: each mitigation still needs evidence in code, configuration, tests or a penetration test.

## Troubleshooting
- Every boundary needs every STRIDE letter: not true; ask all six questions but record only plausible threats. Coverage is checked across the whole model, not per row.
- A boundary has no threats: either it is not a real trust boundary (merge it) or the team has not asked the questions yet; add the threat that worried you in the last incident.
- A threat is accepted but the review date passed: re-open it, re-check the rationale and set a new date or mitigate it.
- The model is too long to review: group by boundary, drop duplicates and retire rows that no longer match the system; ten to thirty rows for one service is a working size.
- A mitigation says "use encryption" and nothing else: name the mechanism, scope and where it is verified (for example TLS 1.2+ everywhere, KMS keys rotated yearly, asserted by an infrastructure test).
- Nobody updates the model: put the threat model in the same pull request checklist as tests; a new boundary or data store without a threat-model change is an incomplete change.

## Primary Sources
- [OWASP: Threat Modeling Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Threat_Modeling_Cheat_Sheet.html) · [OWASP: Threat Modeling](https://owasp.org/www-community/Threat_Modeling)
- [Threat Modeling Manifesto](https://www.threatmodelingmanifesto.org/) · [Microsoft: threat modeling tool and STRIDE](https://learn.microsoft.com/en-us/azure/security/develop/threat-modeling-tool-threats)
- [Adam Shostack: Threat Modeling book resources](https://threatmodelingbook.com/) · [OWASP community page source](https://github.com/OWASP/www-community/blob/master/pages/Threat_Modeling.md)
