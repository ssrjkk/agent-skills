---
name: webhooks
description: "Deliver and verify webhooks safely: HMAC signatures with timestamp tolerance, rotatable secrets, idempotent receivers, retry policy with full jitter and a dead-letter path."
category: backend
tags: [webhooks, hmac, signatures, idempotency, retries, backend, security, integration]
models: [sonnet, opus, gpt-6, gemini-3, glm-5]
version: 1.0.0
created: 2026-12-21
updated: 2026-12-21
author: ssrjkk
---

# Webhooks

> A webhook is an unauthenticated HTTP request until you prove otherwise — and it will arrive twice, late and out of order.

## Quick Start
1. Sign every delivery: HMAC-SHA256 over `timestamp + "." + raw_body`, sent as `X-Webhook-Signature: v1=<hex>` next to `X-Webhook-Timestamp` and `X-Webhook-Id`.
2. On the receiver, verify the signature in constant time against the raw bytes, reject timestamps outside a short tolerance, then deduplicate by event id before doing any work.
3. On the sender, retry only retryable failures with exponential backoff and full jitter, and move exhausted deliveries to a dead-letter queue with an alert and manual replay.

## When to Use
- When integrating two systems by events: payments, invoices, orders, user lifecycle, CI results.
- When a receiver must decide whether a request really came from the sender and is not a replay.
- When senders retry and your handler is not idempotent yet, or when failed deliveries disappear without a trace.
- For request authentication with user tokens see `security/oauth2-jwt`; for outbound API design see `backend/rest-api-design`; for signing keys storage see `security/secrets-management`.

## Best Practices
- **Sign the raw bytes and the timestamp.** Compute `HMAC-SHA256(secret, "{timestamp}.{raw_body}")` before JSON parsing and send both values in headers. Signing only the parsed payload loses canonicalisation; signing without the timestamp lets an old delivery be replayed forever.
- **Verify in constant time and with a tolerance.** Compare digests with `hmac.compare_digest`, not `==`. Reject timestamps further than a small window (for example five minutes) from your clock; keep servers on NTP. Return `401` for a bad signature and `400` for a stale or malformed header.
- **Make secrets rotatable.** Give each endpoint a long random secret, send every active signature during rotation (`X-Webhook-Signature: v1=<old> v1=<new>`), let the receiver accept any valid `v1` value, then retire the old secret. Never put secrets in URLs, query strings or logs.
- **Design for at-least-once delivery.** Receivers must be idempotent: store processed `X-Webhook-Id` values (unique constraint or dedupe table with TTL), return `2xx` for duplicates without repeating side effects, and tolerate out-of-order events using event timestamps or version numbers.
- **Acknowledge fast, process asynchronously.** Verify, enqueue and return `2xx` within a short timeout; do the work in a worker. A handler that does slow work before responding causes timeouts and duplicate retries.
- **Treat the payload as a hint.** For sensitive actions (refunds, permission changes, deletions) confirm the new state by fetching the resource from the sender's API by id; do not trust amounts, statuses or identities from the body alone.
- **Retry only what can succeed.** Use exponential backoff with full jitter (`random(0, min(cap, base × 2^attempt))`, base around 10 s, cap around 1 h, 5–8 attempts), honour `Retry-After` for `429`/`503`, treat other `4xx` as permanent failures and stop. Random jitter prevents retry storms.
- **Keep a dead-letter path.** After the last attempt move the delivery to a dead-letter queue or table with the last response, alert the endpoint owner and offer replay by event id. Silent drops are how invoices stop syncing for a month.
- **Version the event contract.** Send `id`, `type`, `api_version`, `created_at` and `data`; add fields compatibly, never change the meaning of existing ones, and let consumers ignore unknown fields.
- **Test the ugly paths.** Replay an old timestamp, tamper with one byte of the body, send the same event twice, rotate the secret, return `500` then `200`, and verify the receiver did the side effect exactly once.

## Dependencies
Python 3.10+ and the standard library (`hmac`, `hashlib`, `random`) for the example. No packages and no network. The sender side needs an HTTPS endpoint that answers with status codes.

## Examples

Wire format of one delivery:

```text
POST /hooks/invoices HTTP/1.1
Content-Type: application/json
User-Agent: Acme-Webhooks/1.0
X-Webhook-Id: evt_01J8Z3
X-Webhook-Timestamp: 1800000000
X-Webhook-Signature: v1=<hex HMAC-SHA256 of "1800000000.{raw body}">

{"id":"evt_01J8Z3","type":"invoice.paid","api_version":"2026-12-01","created_at":"2026-12-21T09:40:00Z","data":{"invoice_id":"inv_42"}}
```

The signing and retry helpers, `webhook_security.py`: verify accepts any valid `v1` signature (for secret rotation), retry policy keeps permanent failures permanent and backoff uses full jitter.

```python
import hashlib
import hmac
import random


def sign(secret: str, timestamp: int, body: bytes) -> str:
    """Sign the timestamp and the raw request body so neither can be swapped."""
    message = f"{timestamp}.".encode() + body
    return "v1=" + hmac.new(secret.encode(), message, hashlib.sha256).hexdigest()


def verify(secret: str, timestamp: str, signature: str, body: bytes, now: int, tolerance: int = 300) -> bool:
    """Accept a signature for this secret, a fresh timestamp and the exact body (any v1 signature, for rotation)."""
    if not timestamp.isdigit() or abs(now - int(timestamp)) > tolerance:
        return False
    expected = sign(secret, int(timestamp), body).removeprefix("v1=")
    candidates = [part.strip().removeprefix("v1=") for part in signature.split() if part.strip().startswith("v1=")]
    return any(hmac.compare_digest(expected, candidate) for candidate in candidates)


def should_retry(status: int) -> bool:
    """Retry timeouts, rate limits and server errors; treat other 4xx responses as permanent failures."""
    return status in (408, 429) or status >= 500


def retry_delays(attempts: int, base: float = 10.0, cap: float = 3600.0, seed: int = 0) -> list[float]:
    """Full-jitter exponential backoff: a random delay between 0 and min(cap, base * 2**attempt)."""
    rng = random.Random(seed)
    return [round(rng.uniform(0, min(cap, base * 2 ** attempt)), 1) for attempt in range(attempts)]


if __name__ == "__main__":
    secret, body, now = "whsec_demo", b'{"id":"evt_1","type":"invoice.paid"}', 1_800_000_000
    header = sign(secret, now, body)
    print("valid:", verify(secret, str(now), header, body, now))
    print("tampered body:", verify(secret, str(now), header, body + b" ", now))
    print("stale timestamp:", verify(secret, str(now - 301), sign(secret, now - 301, body), body, now))
    print("rotating:", verify("whsec_new", str(now), sign("whsec_old", now, body) + " " + sign("whsec_new", now, body), body, now))
    print("retry delays:", ", ".join(f"{delay:.1f}s" for delay in retry_delays(4, seed=7)))
    print("retry statuses:", {status: should_retry(status) for status in (200, 400, 408, 429, 500, 503)})
```

The retry policy behind `should_retry` and `retry_delays`:

```text
response            action
2xx                 delivered; record the result and stop
408, 429, 5xx       retry with exponential backoff and full jitter (base 10 s, cap 1 h, 5-8 attempts)
other 4xx           permanent failure: fix the endpoint or the payload, do not retry
timeouts, resets    treated like 5xx
after last attempt  move to the dead-letter queue, alert the owner, allow manual replay by event id
Retry-After header  honour it for 429 and 503 before the next attempt
```

What the script prints when run as is (`python webhook_security.py`):

```text
valid: True
tampered body: False
stale timestamp: False
rotating: True
retry delays: 3.2s, 3.0s, 26.0s, 5.8s
retry statuses: {200: False, 400: False, 408: True, 429: True, 500: True, 503: True}
```

## Step-by-Step
1. Define the event envelope (`id`, `type`, `api_version`, `created_at`, `data`) and write it down as a contract.
2. On the sender: generate a long random secret per endpoint, sign `timestamp.body`, attach the three headers and send JSON over HTTPS only.
3. On the receiver: read the raw body before parsing, verify the signature and timestamp tolerance, return `401`/`400` on failure and log the event id without secrets.
4. Add idempotency: insert the event id into a dedupe table inside the same transaction as the side effect; duplicates return `200` and change nothing.
5. Enqueue accepted events and return `2xx` quickly; process in a worker with retries of its own for downstream failures.
6. Implement sender retries with full jitter and `Retry-After` support; stop on permanent `4xx`; dead-letter exhausted deliveries and alert.
7. Rotate secrets with dual signatures; rehearse replay, tampering, duplicate and `500 → 200` scenarios in tests before launch.

## Validation
- `python webhook_security.py` exits 0 and prints `valid: True`, `tampered body: False`, `stale timestamp: False`, `rotating: True`, the jittered delays and the status map `{200: False, 400: False, 408: True, 429: True, 500: True, 503: True}`.
- `verify` accepts a signature when the timestamp is exactly at the tolerance edge and rejects it one second beyond; it rejects non-numeric timestamps and signatures with an unknown version prefix.
- A receiver test sends the same event id twice and asserts the side effect happened once; a tampered body and a replayed old timestamp both return `401`/`400`.
- `retry_delays` is deterministic for a fixed seed, stays within `[0, min(cap, base × 2^attempt)]` and never exceeds the cap.
- The helpers cover signing, verification and retry classification; delivery queues, dead-letter storage and secret storage are integration work that must be tested in the target system.

## Troubleshooting
- Signatures never match: sign the exact raw bytes you send, not a re-serialised JSON; check that the timestamp string in the header is the same one used in the signed message.
- A proxy changes the body: verify before any middleware re-writes or parses the payload, or disable transformation on that route.
- Valid deliveries are rejected after a clock jump: sync servers with NTP and keep a tolerance of a few minutes, not seconds; reject only clearly stale timestamps.
- Retries hammer a struggling endpoint: add full jitter and a cap, honour `Retry-After`, and back off per endpoint, not globally across all customers.
- The same event is processed twice: the dedupe check and the side effect are not atomic; put both in one transaction with a unique constraint on the event id.
- A webhook URL leaked and forged events arrive: signatures stop forgeries; rotate the secret, verify the sender's source, and never rely on URL secrecy alone.
- Deliveries vanish with no alert: add the dead-letter queue, an alert on queue depth and a replay tool keyed by event id.

## Primary Sources
- [Standard Webhooks specification](https://github.com/standard-webhooks/standard-webhooks/blob/main/spec/standard-webhooks.md) · [Standard Webhooks](https://www.standardwebhooks.com/)
- [Stripe: webhooks and signature verification](https://docs.stripe.com/webhooks) · [GitHub: validating webhook deliveries](https://docs.github.com/en/webhooks/using-webhooks/validating-webhook-deliveries) · [GitHub: best practices for using webhooks](https://docs.github.com/en/webhooks/using-webhooks/best-practices-for-using-webhooks)
- [Python hmac: compare_digest](https://docs.python.org/3/library/hmac.html)
