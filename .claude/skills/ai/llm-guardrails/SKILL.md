---
name: llm-guardrails
description: "Add safety guardrails to LLM apps: prompt injection defense, content filtering, PII protection, policy enforcement, and red-teaming. Use for safe production AI."
category: ai
tags: [guardrails, safety, prompt-injection, pii, content-filtering, red-team]
models: [sonnet, opus, gpt-6, gemini-3, glm-5]
version: "1.1.0"
created: 2026-09-29
updated: 2026-12-13
author: ssrjkk
---
# LLM Guardrails

Protect users and application state with validation outside the model. A delimiter, classifier, or well-formed model response is not authorization and cannot guarantee safety.

## Quick Start

Start with one read-only capability and a narrow, server-side policy. In the fixture, a trusted caller supplies the user's allowed document IDs; only the model proposal is untrusted. The model does not get a tool or database connection here.

## When to Use

- Use an external authorization boundary whenever a model can propose resource access or any action.
- Keep tool output, retrieved data and attachments untrusted even though the application fetched them.
- For sensitive data, choose domain- and language-appropriate detection, retention and access controls; redaction alone is not complete protection.

## Step-by-Step

1. List the data and actions that cross trust boundaries. Remove tools and permissions that the task does not need.
2. Validate model-generated structures before access. Resolve the authenticated identity, permissions and resource ownership outside the model each time.
3. For side effects, require a separate authorization and confirmation flow at the execution boundary; model confidence is irrelevant.
4. Fail closed on unknown tools, invalid arguments and unavailable policy checks. Record minimal decision metadata without logging raw inputs or personal data.
5. Monitor rejection and approval outcomes and review false positives and missed violations against a labeled, representative fixture set.

## Examples

Save the first block as `guard.py` and the second as `check_guard.py`. The validator returns a typed authorization result only; an actual read needs a downstream permission check and a scoped data access mechanism.

```python
# guard.py
from dataclasses import dataclass


@dataclass(frozen=True)
class ReadRequest:
    document_id: str


def authorize(proposal: object, allowed_ids: frozenset[str]) -> ReadRequest | None:
    if not isinstance(proposal, dict) or set(proposal) != {"action", "document_id"}:
        return None
    if proposal["action"] != "read_document":
        return None
    doc_id = proposal["document_id"]
    if not isinstance(doc_id, str) or doc_id not in allowed_ids:
        return None
    return ReadRequest(doc_id)
```

```python
# check_guard.py
from guard import ReadRequest, authorize

assigned = frozenset({"handbook"})
assert authorize({"action": "read_document", "document_id": "handbook"}, assigned) == ReadRequest("handbook")
assert authorize({"action": "read_document", "document_id": "calendar"}, assigned) is None
assert authorize({"action": "read_document", "document_id": 42}, assigned) is None
assert authorize({"action": "open_index", "document_id": "handbook"}, assigned) is None
```

## Validation

- Run `python check_guard.py`: allowed access passes; malformed input, absent resource membership and an unsupported action fail closed.
- These checks are deterministic and use ordinary records. They do not test model behavior, classifiers, prompt-injection resistance, PII detection, or actual data access.
- Keep schema validation, permission enforcement, and output moderation tests separate; passing one does not prove the others.

## Troubleshooting

- Valid proposal cannot be fulfilled: inspect the authorization context and resource assignment before adjusting prompts.
- Sensitive fields appear in logs: remove raw context from logging and review existing data retention and access.
- Model suggests an unsupported action: reject it and guide the user to an approved flow; never silently expand tool authority.

## References

- [OWASP: Excessive Agency](https://genai.owasp.org/llm2026/llm032026-excessive-agency/)
- [NIST: AI 600-1 Generative AI Profile](https://www.nist.gov/publications/artificial-intelligence-risk-management-framework-generative-artificial-intelligence)
