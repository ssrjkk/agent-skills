---
name: hl7-fhir
description: "Build healthcare integrations with HL7 FHIR: resources, operations, SMART on FHIR apps, and clinical data exchange. Use for health IT interoperability."
category: healthcare
tags: [hl7, fhir, healthcare, interoperability, smart-on-fhir, clinical, api, resources]
models: [sonnet, opus, gpt-6, gemini-3, glm-5]
version: "1.1.0"
created: 2026-09-29
updated: 2026-12-13
author: ssrjkk
---
# HL7 FHIR R4: Search and Integration

Use this skill to read a synthetic FHIR R4 search result and plan a versioned integration. The example is local, makes no network calls, and contains no patient data or authorization tokens.

## Quick Start

Pin the FHIR version and implementation guide of the system you actually integrate. Discover supported resources, search parameters and profiles from its CapabilityStatement and implementation guide rather than assuming R4 and R5 behavior are interchangeable.

## When to Use

- Use versioned FHIR resources and profiles to integrate applications and clinical systems.
- Use captured, synthetic response pages to test parsing before enabling a real client.
- A valid resource does not establish clinical accuracy, identity or legal authorization.

## Step-by-Step

1. Agree on versions, profiles, terminology, search parameters and available interactions. Treat terminology and reference validation independently of JSON syntax.
2. For a SMART App Launch user-facing app, discover authorization configuration at the FHIR server's SMART well-known endpoint; use registered redirect URIs, validated state and PKCE according to the guide. Don't construct authorization URLs by guessing server paths.
3. For a search, distinguish match, include, and outcome entries by search mode. `Bundle.total` is not the count of entries on one page. Follow the server's continuation link as opaque navigation, subject to authorization and a trusted destination policy before attaching credentials.
4. Set deadlines and bounded pagination; treat HTTP authorization failures and unexpected operation outcomes as distinct failure modes. Do not log tokens or clinical payloads.
5. Validate against the agreed FHIR profiles and terminology with the official validator and synthetic cases before conformance claims.

## Examples

Save as `fhir_pages.py` and `check_pages.py`. The function reads pages from an offline dictionary and returns matching Observation IDs only. Its narrow fixture contract requires explicit `entry.search.mode` and resource IDs and is not a general FHIR validator. The inert `urn:fixture:*` keys stand in for opaque server links.

```python
# fhir_pages.py
def observation_matches(pages, start, max_pages=10):
    if max_pages < 1:
        raise ValueError("page limit must be positive")
    url, visited, matches = start, set(), []
    while url is not None:
        if url in visited or len(visited) >= max_pages:
            raise ValueError("pagination cycle or limit")
        if url not in pages:
            raise ValueError("missing offline page")
        visited.add(url)
        bundle = pages[url]
        if bundle.get("resourceType") != "Bundle" or bundle.get("type") != "searchset":
            raise ValueError("expected searchset Bundle")
        for entry in bundle.get("entry", []):
            mode = entry.get("search", {}).get("mode")
            if mode not in {"match", "include", "outcome"}:
                raise ValueError("missing or unsupported search mode")
            resource = entry["resource"]
            if mode == "match" and resource["resourceType"] == "Observation":
                matches.append(resource["id"])
        next_links = [link["url"] for link in bundle.get("link", []) if link["relation"] == "next"]
        if len(next_links) > 1:
            raise ValueError("multiple continuation links")
        url = next_links[0] if next_links else None
    return matches
```

```python
# check_pages.py
from fhir_pages import observation_matches


def item(kind, mode, identity):
    resource = {"resourceType": kind, "id": identity}
    if kind == "Observation":
        resource.update(status="final", code={"text": "Synthetic fixture"})
    elif kind == "OperationOutcome":
        resource["issue"] = [{"severity": "information", "code": "informational"}]
    return {"resource": resource, "search": {"mode": mode}}


def page(entries, links=()):
    return {"resourceType": "Bundle", "type": "searchset", "entry": entries, "link": links}


a, b = "urn:fixture:a", "urn:fixture:b"
pages = {
    a: page([item("Observation", "match", "a"), item("Observation", "include", "related")],
            [{"relation": "next", "url": b}]),
    b: page([item("OperationOutcome", "outcome", "notice"), item("Observation", "match", "b")]),
}
assert observation_matches(pages, a) == ["a", "b"]

pages[b]["link"] = [{"relation": "next", "url": a}]
try:
    observation_matches(pages, a)
except ValueError as exc:
    assert str(exc) == "pagination cycle or limit"
else:
    raise AssertionError("cycle was not rejected")
```

## Validation

- Run `python check_pages.py`: two pages yield the matching IDs, not included resources or advisory outcomes. A loop in the page links raises an error.
- Evaluate malformed responses and outcome handling against the target interface, separately from profiles, terminology, SMART and uptime. This exercise does not connect to an EHR or verify any of those.

## Troubleshooting

- Missing rows: check `next` links, authorization scope, supported search parameters and OperationOutcome messages.
- Wrong resource shape: confirm version, profile and media type; avoid moving a payload from one release to another without mapping.
- Authorization succeeds but resources are unavailable: verify scopes, launch context, and server-side access policy instead of assuming access follows from receiving a token.

## References

- [HL7 FHIR R4: Search](https://hl7.org/fhir/R4/search.html)
- [HL7 FHIR R4: CapabilityStatement](https://hl7.org/fhir/R4/capabilitystatement.html)
- [HL7 SMART App Launch 2.2: Launch and authorization](https://hl7.org/fhir/smart-app-launch/app-launch.html)
- [HL7 FHIR R4: Validation](https://hl7.org/fhir/R4/validation.html)
