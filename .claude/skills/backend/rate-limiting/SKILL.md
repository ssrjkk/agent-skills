---
name: rate-limiting
description: "Design fair API rate limits: token bucket and sliding-window algorithms, identity-based keys, atomic shared counters, 429 with accurate Retry-After and client retry guidance."
category: backend
tags: [rate-limiting, api, throttling, token-bucket, redis, backend, resilience, retry-after]
models: [sonnet, opus, gpt-6, gemini-3, glm-5]
version: 1.0.0
created: 2026-12-21
updated: 2026-12-21
author: ssrjkk
---

# Rate Limiting

> A rate limit is a promise about fairness under pressure. Get the key, the algorithm and the rejection right, or it becomes an outage generator.

## Quick Start
1. Decide what you are protecting and whom you are limiting: per API key or user, per route, per plan, per IP only for anonymous traffic.
2. Pick the algorithm for the shape: token bucket for burst plus sustained rate, sliding-window log for exact small limits such as login and OTP.
3. On rejection return `429` with `Retry-After` computed from the bucket state, plus `RateLimit-Limit`, `RateLimit-Remaining` and `RateLimit-Reset`; keep counters atomic across replicas.

## When to Use
- When exposing an API, login, OTP, signup, search, export or webhook endpoint to untrusted or shared traffic.
- When one tenant's batch job starves everyone else, or retries turn a small slowdown into a retry storm.
- When limits exist only per process and adding replicas silently multiplied them.
- For webhook retry behaviour on the client side see `backend/webhooks`; for overload handling at the SRE level see `devops/sre-slos`; for abuse and auth see `security/oauth2-jwt`.

## Best Practices
- **Key on identity, then scope.** Prefer API key, user or tenant id, then route or method, then plan. IP-only limits break users behind NAT and carrier-grade NAT and punish shared offices; use IP only for unauthenticated traffic as a coarse outer layer. Never derive the key from a client-supplied header you do not verify.
- **Match the algorithm to the shape.** Token bucket: `capacity` tokens refilled at `refill_rate` per second — one number for burst, one for sustained rate, O(1) memory, smooth for public APIs. Sliding-window log: exact count in any window, O(limit) memory — good for small strict limits like 5 OTPs per 10 minutes. Fixed windows allow double bursts at the boundary; avoid them for enforcement.
- **Refill lazily and survive clock trouble.** Store tokens and the last update time per key; refill on access as `min(capacity, tokens + max(0, now - last) × refill_rate)`. A timestamp that moves backwards must not mint tokens. Use integer milliseconds or a monotonic clock to avoid floating-point boundary surprises.
- **Make the decision atomic.** In-process buckets multiply the limit by the number of replicas. Keep counters in a shared store with an atomic operation (Redis `INCR` + `EXPIRE`, a Lua script or GCRA), or accept a documented approximate limit with a local token bucket per instance.
- **Reject usefully.** Reply `429 Too Many Requests` with `Retry-After` in whole seconds, rounded up from the real wait (`(cost − tokens) / refill_rate`), and `RateLimit-Limit`, `RateLimit-Remaining`, `RateLimit-Reset` headers. An accurate `Retry-After` lets well-behaved clients wait instead of hammering.
- **Layer the limits.** Coarse per-IP at the edge or WAF, per-key at the gateway, per-tenant and per-route in the application; separate, stricter limits for authentication, OTP and password reset; cost-based limits (weighted tokens) for expensive exports and searches.
- **Decide the outage behaviour up front.** If the limiter store is unavailable: fail-open with a coarse local limit and an alert keeps the API serving; fail-closed protects a fragile backend. Write down which one you chose and why.
- **Do not turn rate limits into account lockouts.** An attacker can spend a victim's quota by guessing their key; keep abuse detection and temporary blocks separate from ordinary throttling, and never lock accounts permanently from 429s.
- **Tell clients how to retry.** Exponential backoff with jitter on `429` and `503`, honour `Retry-After`, and stop retrying other `4xx`. Document the limits per plan and return the headers on every response, not only on rejections.

## Dependencies
Python 3.10+ and the standard library (`collections`) for the example. Production counters need an atomic shared store such as Redis; the example runs in process for clarity.

## Examples

Token bucket and sliding-window log, `rate_limit.py`: lazy refill with O(1) state per key and an exact window log for small strict limits.

```python
from collections import deque


class TokenBucket:
    """Per-key token bucket with lazy refill: capacity tokens, refill_rate tokens per second."""

    def __init__(self, capacity: int, refill_rate: float) -> None:
        self.capacity = capacity
        self.refill_rate = refill_rate
        self._tokens: dict[str, float] = {}
        self._updated: dict[str, float] = {}

    def allow(self, key: str, now: float, cost: int = 1) -> tuple[bool, float]:
        """Return (allowed, retry_after_seconds); refill happens before the decision."""
        tokens = self._tokens.get(key, float(self.capacity))
        last = self._updated.get(key, now)
        anchor = max(last, now)  # a clock that moves backwards never mints tokens
        tokens = min(self.capacity, tokens + (anchor - last) * self.refill_rate)
        allowed = tokens >= cost
        self._tokens[key] = tokens - cost if allowed else tokens
        self._updated[key] = anchor
        return (True, 0.0) if allowed else (False, round((cost - tokens) / self.refill_rate, 2))


class SlidingWindow:
    """Exact sliding-window log: at most `limit` accepted requests in any window of `seconds`."""

    def __init__(self, limit: int, seconds: float) -> None:
        self.limit = limit
        self.seconds = seconds
        self._hits: dict[str, deque[float]] = {}

    def allow(self, key: str, now: float) -> bool:
        hits = self._hits.setdefault(key, deque())
        while hits and hits[0] <= now - self.seconds:
            hits.popleft()
        if len(hits) >= self.limit:
            return False
        hits.append(now)
        return True


if __name__ == "__main__":
    bucket = TokenBucket(capacity=3, refill_rate=1.0)
    for key, now in [("a", 0.0), ("a", 0.0), ("a", 0.0), ("a", 0.0), ("a", 0.5), ("a", 1.0), ("b", 1.0)]:
        allowed, retry = bucket.allow(key, now)
        print(f"{key} t={now:.1f} allowed={allowed} retry_after={retry}")
    window = SlidingWindow(limit=2, seconds=10.0)
    print("window:", [window.allow("k", t) for t in (0, 1, 9, 10, 11, 20)])
```

What the script prints: a burst of three is allowed, the fourth and the half-refilled fifth are rejected with the exact wait, a second key has its own bucket, and the window frees slots exactly at the boundary.

```text
a t=0.0 allowed=True retry_after=0.0
a t=0.0 allowed=True retry_after=0.0
a t=0.0 allowed=True retry_after=0.0
a t=0.0 allowed=False retry_after=1.0
a t=0.5 allowed=False retry_after=0.5
a t=1.0 allowed=True retry_after=0.0
b t=1.0 allowed=True retry_after=0.0
window: [True, True, False, True, True, True]
```

Choosing an algorithm and what goes on the wire:

```text
algorithm      burst behaviour                 memory per key    best for
token bucket   burst up to capacity, then rate O(1)              public APIs, per-user quotas, smooth throttling
sliding log    exact count in any window      O(limit)          strict contracts, low limits, login and OTP endpoints
fixed window   double burst at window edges   O(1)              coarse dashboards only; avoid for enforcement

Rejection: HTTP 429, Retry-After: <whole seconds, rounded up>, RateLimit-Limit, RateLimit-Remaining, RateLimit-Reset
Headers on every response, not only on 429; document limits per plan; key = identity first, route second, IP last.
```

Edges worth a test before shipping:

```text
1. Exactly at capacity: request number capacity + 1 is the first 429, with Retry-After >= 1.
2. Refill math: at half the refill period a request costs one token and reports the remaining half period.
3. Clock: a timestamp earlier than the last update never adds tokens; prefer integer milliseconds or a monotonic clock.
4. Key isolation: tenant B is not affected by tenant A exhausting its bucket.
5. Atomicity: two concurrent requests cannot both spend the last token (use a shared store with an atomic operation).
6. Outage: with the limiter store down the API follows the documented fail-open or fail-closed behaviour and alerts.
```

## Step-by-Step
1. List endpoints, their cost and who calls them; assign a key (API key or user, then route, then IP for anonymous only) and a plan limit.
2. Choose token bucket for burst plus sustained rate or a sliding log for small exact limits; write the numbers as configuration, not constants in code.
3. Implement the atomic decision in the shared store; keep a per-instance fallback only as a documented coarse layer.
4. Emit `RateLimit-*` headers on every response and `429` with `Retry-After` computed from the real wait.
5. Define the store-outage behaviour, alerting on it and on rejection rates per key.
6. Test the edges listed above, including concurrent requests and clock rollback.
7. Document limits per plan and client retry guidance (backoff with jitter, honour `Retry-After`); review limits after incidents.

## Validation
- `python rate_limit.py` exits 0 and prints the eight lines shown above: three allowed requests, `retry_after=1.0` on the fourth, `retry_after=0.5` after half a second, refill at `t=1.0`, an isolated bucket for key `b`, and the window result `[True, True, False, True, True, True]`.
- `TokenBucket.allow` returns `False` only when `tokens < cost`, never refills beyond `capacity`, never adds tokens when time moves backwards and computes `retry_after` as `(cost − tokens) / refill_rate`.
- `SlidingWindow.allow` accepts exactly `limit` requests inside any window of `seconds` and frees a slot at `now − seconds` inclusive.
- The example is in-process: production validation must show that the shared store makes the check atomic across replicas and that `429` responses carry accurate `Retry-After` and `RateLimit-*` headers.

## Troubleshooting
- Limits seem multiplied after scaling: buckets live in each process; move counters to a shared store with an atomic decrement or divide the per-instance limit deliberately.
- Clients ignore `Retry-After`: it is missing, zero or far too large; compute it from the real token deficit and send it on every 429.
- Legitimate users behind one office IP get blocked: switch from IP keys to authenticated keys for logged-in traffic and raise the anonymous IP layer.
- A burst passes although the limit is low: that is token bucket capacity — lower capacity for strict limits or use a sliding log.
- Retries make overload worse: add jittered backoff on clients, honour `Retry-After`, and consider shedding load before the backend saturates.
- Limits flap around midnight or on clock changes: fixed windows and wall clocks; use monotonic time or store time and sliding or token-bucket algorithms.
- The limiter store outage takes the API down: decide fail-open with a local coarse limit or fail-closed on purpose, alert on the condition and document it.

## Primary Sources
- [RFC 6585: 429 Too Many Requests](https://www.rfc-editor.org/rfc/rfc6585) · [IETF draft: RateLimit header fields for HTTP](https://datatracker.ietf.org/doc/draft-ietf-httpapi-ratelimit-headers/)
- [Token bucket](https://en.wikipedia.org/wiki/Token_bucket) · [Generic cell rate algorithm](https://en.wikipedia.org/wiki/Generic_cell_rate_algorithm)
- [Stripe: rate limits](https://docs.stripe.com/rate-limits) · [NGINX: rate limiting with limit_req](https://blog.nginx.org/blog/rate-limiting-nginx) · [Redis: usage patterns](https://redis.io/docs/latest/develop/use/patterns/)
