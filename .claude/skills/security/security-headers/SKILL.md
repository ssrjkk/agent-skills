---
name: security-headers
description: "Audit HTTP response headers and Content Security Policy for a site: required headers, a restrictive CSP, CORS and cookie flags, with a repeatable header checker."
category: security
tags: [security, headers, csp, hsts, cookies, cors, http, audit]
models: [sonnet, opus, gpt-6, gemini-3, glm-5]
version: 1.0.0
created: 2026-12-21
updated: 2026-12-21
author: ssrjkk
---

# Security Headers

> Headers are the cheap half of defense in depth: a few lines of configuration that remove whole classes of attacks — if they are actually strict and actually sent.

## Quick Start
1. Capture the real response headers (`curl -sI https://example.com/`) into `headers.txt`; do not audit the middleware config instead of the response.
2. Run the header audit from Examples; fix missing headers, short HSTS, weak referrer policy, CSP holes, permissive CORS and cookie flags.
3. Roll out CSP with `Content-Security-Policy-Report-Only` first, read the reports, then switch to enforcement and keep the audit in CI.

## When to Use
- Before launching a site or after adding a CDN, reverse proxy, payment widget or third-party script that may change response headers.
- When a penetration test or bug bounty reports missing CSP, weak HSTS or cookies without flags.
- When hardening an API: CORS policy, cookie flags and headers on JSON responses as well as HTML.
- For the wider application checklist use `security/owasp-web-security`; for authentication flows use `security/oauth2-jwt`.

## Best Practices
- **Audit the response, not the intention.** Headers can be dropped or rewritten by proxies, load balancers and CDNs; capture the real response with `curl -sI` or browser DevTools for every host, scheme and environment.
- **Baseline set for HTML responses.** `Content-Security-Policy`, `Strict-Transport-Security: max-age=31536000; includeSubDomains`, `X-Content-Type-Options: nosniff`, `Referrer-Policy: strict-origin-when-cross-origin` (or stricter), `Permissions-Policy` denying unused features, `Cross-Origin-Opener-Policy: same-origin`. Add `Cross-Origin-Resource-Policy: same-origin` where cross-origin embedding is not required.
- **CSP starts restrictive.** `default-src 'self'` as fallback; no `'unsafe-inline'` or `'unsafe-eval'` in `script-src` — use nonces or hashes for the inline scripts you truly need; no `*` or bare `https:` in script sources; `object-src 'none'`, `base-uri 'self'` or `'none'`, `frame-ancestors 'none'` or `'self'`, `form-action 'self'`, `upgrade-insecure-requests`. `frame-ancestors` replaces `X-Frame-Options`, which stays only for legacy clients.
- **Roll CSP out in two steps.** Send `Content-Security-Policy-Report-Only` with `report-to`/`report-uri`, collect violations for the real pages, fix the policy, then enforce. Keep a report endpoint in production to notice breakage.
- **HSTS for a year and beyond.** Only after HTTPS works on every subdomain: `max-age=31536000; includeSubDomains`; add `preload` only when you accept the commitment. A short max-age protects almost nobody.
- **Cookies carry flags.** Session cookies: `Secure; HttpOnly; SameSite=Lax` (or `Strict`). Client-readable preferences: `Secure; SameSite=Lax`, HttpOnly not required. Never `SameSite=None` without `Secure`; never session tokens in `localStorage` if an HttpOnly cookie works.
- **CORS is an allowlist.** Never `Access-Control-Allow-Origin: *` together with credentials or on authenticated responses; echo only exact origins from an allowlist and set `Vary: Origin`.
- **Do not advertise versions.** Remove `X-Powered-By` and version banners in `Server`; keep the information an attacker needs out of every response.
- **Headers are not a substitute for input validation.** They reduce impact (XSS, clickjacking, sniffing, downgrade) and never fix injection, broken authorization or leaked secrets.

## Dependencies
`curl` or browser DevTools to capture real responses. Python 3.10+ and no packages for the audit.

## Examples

The audit reads a saved response header block (`curl -sI URL > headers.txt`) and exits 1 on every problem it finds:

```python
from pathlib import Path
import re
import sys

REQUIRED = (
    ("content-security-policy", "add a restrictive Content-Security-Policy"),
    ("strict-transport-security", "add HSTS with at least one year max-age"),
    ("x-content-type-options", "set X-Content-Type-Options: nosniff"),
    ("referrer-policy", "set an explicit Referrer-Policy"),
    ("permissions-policy", "set Permissions-Policy to disable unused features"),
    ("cross-origin-opener-policy", "set Cross-Origin-Opener-Policy: same-origin"),
)
WEAK_REFERRER = {"", "unsafe-url", "no-referrer-when-downgrade"}
SESSION_COOKIE = re.compile(r"(sess|sid|token|auth|login|remember)", re.I)


def parse(text: str) -> tuple[dict[str, str], list[str]]:
    headers: dict[str, str] = {}
    cookies: list[str] = []
    for line in text.splitlines():
        if ":" not in line or line.startswith(("HTTP/", "#")):
            continue
        name, value = line.split(":", 1)
        key = name.strip().lower()
        if key == "set-cookie":
            cookies.append(value.strip())
        else:
            headers[key] = value.strip()
    return headers, cookies


def max_age(value: str) -> int:
    match = re.search(r"max-age=(\d+)", value, re.I)
    return int(match.group(1)) if match else 0


def csp_directives(policy: str) -> dict[str, str]:
    directives: dict[str, str] = {}
    for part in policy.split(";"):
        tokens = part.split()
        if tokens:
            directives[tokens[0].lower()] = " ".join(tokens[1:]).lower()
    return directives


def audit(headers: dict[str, str], cookies: list[str] | None = None, authenticated: bool = True) -> list[str]:
    problems: list[str] = []
    for name, hint in REQUIRED:
        if not headers.get(name, "").strip():
            problems.append(f"missing-header {name}: {hint}")
    xcto = headers.get("x-content-type-options", "")
    if xcto and xcto.lower() != "nosniff":
        problems.append("x-content-type-options: must be nosniff")
    hsts = headers.get("strict-transport-security", "")
    if hsts and max_age(hsts) < 31536000:
        problems.append(f"hsts-max-age: max-age is {max_age(hsts)} seconds; use at least 31536000")
    referrer = headers.get("referrer-policy", "").lower()
    if referrer and referrer in WEAK_REFERRER:
        problems.append(f"weak-referrer-policy: {referrer}")
    policy = headers.get("content-security-policy", "")
    if policy:
        directives = csp_directives(policy)
        script = directives.get("script-src", directives.get("default-src", ""))
        if "default-src" not in directives:
            problems.append("csp-default-src: add default-src 'self' as the fallback")
        if "'unsafe-inline'" in script or "'unsafe-eval'" in script:
            problems.append("csp-unsafe-script: replace 'unsafe-inline' and 'unsafe-eval' with nonces or hashes")
        if "*" in script.split() or "https:" in script.split():
            problems.append("csp-wildcard-script: list explicit script origins instead of * or https:")
        if directives.get("object-src") != "'none'":
            problems.append("csp-object-src: set object-src 'none'")
        if "frame-ancestors" not in directives:
            problems.append("csp-frame-ancestors: add frame-ancestors 'none' or 'self'")
        if "base-uri" not in directives:
            problems.append("csp-base-uri: add base-uri 'self' or 'none'")
    if "x-powered-by" in headers:
        problems.append("info-leak: remove X-Powered-By")
    server = headers.get("server", "")
    if server and re.search(r"\d", server):
        problems.append(f"info-leak: hide the server version in Server: {server}")
    origin = headers.get("access-control-allow-origin", "")
    credentials = headers.get("access-control-allow-credentials", "").lower() == "true"
    if origin == "*" and (credentials or authenticated):
        problems.append("cors-wildcard: do not combine Access-Control-Allow-Origin: * with credentials or authenticated responses")
    for cookie in cookies or []:
        name = cookie.split("=", 1)[0].strip()
        attributes = {part.strip().split("=", 1)[0].lower() for part in cookie.split(";")[1:]}
        if "secure" not in attributes:
            problems.append(f"cookie-secure: {name} is missing Secure")
        if "samesite" not in attributes:
            problems.append(f"cookie-samesite: {name} is missing SameSite=Lax or Strict")
        if SESSION_COOKIE.search(name) and "httponly" not in attributes:
            problems.append(f"cookie-httponly: session cookie {name} is missing HttpOnly")
    return problems


if __name__ == "__main__":
    text = Path(sys.argv[1]).read_text(encoding="utf-8")
    headers, cookies = parse(text)
    problems = audit(headers, cookies)
    print("\n".join(problems) if problems else "Headers OK")
    raise SystemExit(1 if problems else 0)
```

A weak response (`headers-weak.txt`): 15 problems, including missing headers, a one-hour HSTS, unsafe CSP, wildcard CORS and a session cookie without flags.

```text
HTTP/1.1 200 OK
Content-Type: text/html; charset=utf-8
Server: nginx/1.18.0
X-Powered-By: Express
Referrer-Policy: unsafe-url
Strict-Transport-Security: max-age=3600
Content-Security-Policy: default-src 'self'; script-src 'self' 'unsafe-inline' https:; frame-ancestors 'self'
Access-Control-Allow-Origin: *
Access-Control-Allow-Credentials: true
Set-Cookie: session=abc123; Path=/
```

The hardened response (`headers-strong.txt`) passes every check:

```text
HTTP/1.1 200 OK
Content-Type: text/html; charset=utf-8
Content-Security-Policy: default-src 'self'; script-src 'self' 'nonce-r4nd0m'; style-src 'self'; img-src 'self' data:; connect-src 'self'; object-src 'none'; base-uri 'self'; form-action 'self'; frame-ancestors 'none'; upgrade-insecure-requests
Strict-Transport-Security: max-age=31536000; includeSubDomains
X-Content-Type-Options: nosniff
Referrer-Policy: strict-origin-when-cross-origin
Permissions-Policy: camera=(), microphone=(), geolocation=(), payment=()
Cross-Origin-Opener-Policy: same-origin
Cross-Origin-Resource-Policy: same-origin
Set-Cookie: session=r4nd0m; Path=/; Secure; HttpOnly; SameSite=Lax
Set-Cookie: theme=dark; Path=/; Secure; SameSite=Lax
```

CSP directives to start from:

```text
directive        what it limits                              safe starting value
default-src      everything not listed below                 'self'
script-src       JavaScript sources; nonces or hashes        'self' 'nonce-<random>'
style-src        stylesheets                                 'self'
img-src          images                                      'self' data:
connect-src      fetch, XHR, WebSocket                       'self'
object-src       plugins and <object>                        'none'
base-uri         <base> hijacking                            'self' or 'none'
form-action      where forms may submit                      'self'
frame-ancestors  who may embed this page                     'none' or 'self'
Roll out Content-Security-Policy-Report-Only first, read the reports, then enforce.
```

## Step-by-Step
1. Capture headers with `curl -sI` for every host, scheme and environment: apex, `www`, app, API, static assets, behind each CDN.
2. Run the audit on each response and group findings by header; fix the missing baseline headers first.
3. Raise HSTS to one year with `includeSubDomains` once every subdomain serves HTTPS; never add `preload` casually.
4. Build the CSP from the real resource list; replace inline scripts with nonces or hashes and ship it in report-only mode.
5. Read the reports for real traffic, tighten exceptions, then switch to `Content-Security-Policy` and keep a report endpoint.
6. Fix cookies (Secure, HttpOnly for sessions, SameSite) and CORS (exact origins, `Vary: Origin`, no wildcard with credentials).
7. Remove version banners and add the audit as a scheduled or CI check; re-run after every proxy or CDN change.

## Validation
- The audit exits 1 on the weak response and lists `missing-header`, `hsts-max-age`, `weak-referrer-policy`, `csp-unsafe-script`, `csp-wildcard-script`, `csp-object-src`, `csp-base-uri`, `info-leak`, `cors-wildcard`, `cookie-secure`, `cookie-samesite` and `cookie-httponly`.
- The audit exits 0 with `Headers OK` on the hardened response; a client-readable `theme` cookie without HttpOnly passes, while a `session` cookie without HttpOnly is flagged.
- Captured headers come from the deployed response, not only from local middleware; the report names host, environment and capture date.
- The checker covers common headers and cookies; it is not a CSP evaluator, a penetration test or proof that the application validates input or authorizes requests correctly.

## Troubleshooting
- A header set in the app is missing in production: a proxy or CDN strips or overrides it; fix it at the outermost layer that actually sends the response.
- CSP breaks the page in enforce mode: compare the report-only violations with the policy, add nonces or hashes for legitimate inline scripts and avoid widening all of `script-src`.
- Some third-party widget requires `'unsafe-inline'`: isolate it on its own route or iframe, or replace it; do not weaken the policy for the whole site.
- HSTS ignored by browsers: it is only honored over HTTPS; fix certificate and redirect issues first, then raise max-age.
- Login breaks after adding `SameSite=Strict`: use `Lax` for session cookies that must survive top-level navigation from email links.
- `Access-Control-Allow-Origin: *` is flagged on a public API: if the endpoint is truly anonymous and credential-less, document the exception and pass `authenticated=False`; never relax it on authenticated routes.

## Primary Sources
- [OWASP: HTTP Security Response Headers Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/HTTP_Headers_Cheat_Sheet.html) · [OWASP: Content Security Policy Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Content_Security_Policy_Cheat_Sheet.html)
- [W3C: Content Security Policy Level 3](https://www.w3.org/TR/CSP3/) · [RFC 6797: HTTP Strict Transport Security](https://www.rfc-editor.org/rfc/rfc6797)
- [MDN: Content Security Policy](https://developer.mozilla.org/en-US/docs/Web/HTTP/Guides/CSP) · [MDN: Strict-Transport-Security](https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/Strict-Transport-Security) · [MDN: X-Content-Type-Options](https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/X-Content-Type-Options)
- [MDN: Referrer-Policy](https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/Referrer-Policy) · [MDN: Permissions-Policy](https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/Permissions-Policy) · [MDN: Cross-Origin-Opener-Policy](https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/Cross-Origin-Opener-Policy) · [MDN: Set-Cookie](https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/Set-Cookie)
