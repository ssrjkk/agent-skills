---
name: oauth2-jwt
description: "Use an established identity provider and verify the API access-token contract locally with a maintained library."
category: security
tags: [oauth2, jwt, auth, security, authentication]
models: [sonnet, opus, gpt-6, gemini-3, glm-5]
version: 1.1.0
created: 2026-05-14
updated: 2026-12-13
---
# OAuth 2.0, OpenID Connect and JWT

## When to Use

- Use for delegated API authorization with OAuth 2.0 or sign-in with OpenID Connect. OAuth itself is not an identity protocol.
- Access tokens may be opaque. Verify the format and validation contract of your provider before choosing JWT code.

## Dependencies

```bash
python -m pip install PyJWT==2.15.1
```

## Quick Start

Save as `demo.py` and use the command below.

```python
from datetime import datetime, timedelta, timezone
from secrets import token_bytes

import jwt

# Offline fixture only: production verifiers use issuer-managed trust material.
key = token_bytes(32)
issuer = "https://issuer.example"
audience = "reports-api"
now = datetime.now(timezone.utc)
token = jwt.encode(
    {"iss": issuer, "aud": audience, "sub": "user-42",
     "iat": now, "exp": now + timedelta(minutes=5)},
    key,
    algorithm="HS256",
)

claims = jwt.decode(
    token,
    key,
    algorithms=["HS256"],
    issuer=issuer,
    audience=audience,
    options={"require": ["iss", "aud", "sub", "iat", "exp"]},
)
assert claims["sub"] == "user-42"
assert jwt.__version__ == "2.15.1"
print("JWT verification OK")
```

```bash
python demo.py
```

## Examples

```text
API: validate the access token for this issuer and this API before enforcing local policy.
Client: use the provider's OpenID Connect integration for user identity.
Offline demo: HS256 with a random process-local key, not a recommendation to share a production symmetric key.
```

## Step-by-Step

1. Use the provider SDK and authorization code flow with PKCE (S256); register exact redirect URIs. Use mature libraries for browser transaction checks and OIDC validation.
2. Keep ID tokens for the client identity flow, not as API credentials. For JWT access tokens, configure trusted issuer, key source, allowed algorithms, audience, and the provider's required claims and token-profile rules.
3. Use the provider's trusted key metadata and follow its rollover behavior. Never choose the algorithm or trust source from token input. For opaque access tokens use the provider's supported validation mechanism.
4. Plan refresh lifetime and revocation. RFC 9700 requires public-client refresh tokens to be sender-constrained or use rotation. Perform resource authorization independently of token validation.

## Validation

- Demo checks offline signature/claim validation on a short-lived local fixture, with PyJWT 2.15.1.
- Before release exercise provider integration, environment-specific keys, expiry handling, key rotation and downstream object permissions. No OAuth or network flow is run here.

## Troubleshooting

- Valid provider tokens fail: compare token type, issuer, audience and key environment against the registered API contract.
- Do not relax verification to silence a configuration failure.

## Primary Sources

- [IETF RFC 9700: OAuth 2.0 Security BCP](https://www.rfc-editor.org/rfc/rfc9700.html)
- [IETF RFC 8725: JWT Security BCP](https://www.rfc-editor.org/rfc/rfc8725.html)
- [OpenID Connect Core](https://openid.net/specs/openid-connect-core-1_0.html)
- [PyJWT API](https://pyjwt.readthedocs.io/en/stable/api.html)
