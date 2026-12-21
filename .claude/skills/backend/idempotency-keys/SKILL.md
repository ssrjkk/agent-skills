---
name: idempotency-keys
description: "Make retried writes safe with idempotency keys: request fingerprinting, stored responses, 409 in-flight and 422 reuse conflicts, 24-hour TTL and a key store with fresh, replay and conflict outcomes."
category: backend
tags: [idempotency, api, retries, payments, idempotency-key, reliability, backend, rest]
models: [sonnet, opus, gpt-6, gemini-3, glm-5]
version: 1.0.0
created: 2026-12-21
updated: 2026-12-21
author: ssrjkk
---

# Idempotency Keys

> A timeout is not a failure — it is an unknown. Idempotency keys turn "did my charge go through?" into a safe retry that returns the same answer.

## Quick Start
1. Accept an `Idempotency-Key` request header on every non-idempotent write (payment, order, refund, booking): a client-generated UUIDv4, one key per logical operation, reused only when retrying that same operation.
2. Before running the handler, look the key up in a shared atomic store using the key and a fingerprint of the request: no entry → record `in_flight` and run; same fingerprint and `done` → replay the stored response; `in_flight` → `409 Conflict`; different fingerprint → `422 Unprocessable Content`.
3. Store the outcome under the key with a TTL (24 hours, as Stripe does), return the result to the client, and in production commit the side effect and the stored outcome atomically.

## When to Use
- Payment, order, refund, transfer, booking or provisioning endpoints where a duplicate execution costs money, double-books a resource or triggers a second shipment.
- Any POST that a mobile SDK, API gateway, load balancer or background job may retry automatically after a timeout or dropped connection.
- As the sender side of webhook delivery (receivers also need deduplication; see `backend/webhooks`).
- Not a substitute for operations that are already idempotent: `GET`, `HEAD`, `PUT` and `DELETE` are defined as idempotent in HTTP (RFC 9110), and "set status to paid" needs no key. Keys are for "create", "charge" and "increment".
- For retry and backoff design around 429/503 responses see `backend/rest-api-design` and `backend/rate-limiting`.

## Best Practices
- **The client picks the key, once per logical operation.** Generate a UUIDv4 when the user presses "Pay", persist it with the pending action, and send the same key on every retry until a terminal response arrives; then discard it. Stripe advises V4 UUIDs or another high-entropy random string, allows up to 255 characters, and warns against putting sensitive data (emails, identifiers) in the key.
- **Fingerprint the request.** Hash the account id, method, path and canonical body (sorted keys, stable number formatting) with SHA-256 and store the fingerprint with the key. When a key arrives with a different fingerprint, return `422 Unprocessable Content` (the status the IETF Idempotency-Key draft recommends) without executing anything; Stripe likewise errors when parameters differ from the original request.
- **Replay the stored response verbatim.** Save the status code and body of the first completed call and return exactly those to later retries with the same key and fingerprint, including the same `charge_id`. Never run the handler again for a replay. You may add a replay-indicator header, but clients must not depend on it to be correct.
- **In-flight is a conflict, not a second execution.** Insert the key as `in_flight` with an atomic create-if-absent (a database unique index, Redis `SET NX PX`, DynamoDB conditional put) before calling the handler. A concurrent duplicate gets `409 Conflict` (the IETF draft's recommendation when the original request is still being processed); two workers must never both observe "key absent".
- **Decide the failure policy explicitly.** Stripe saves the status code and body once endpoint execution begins, including 500 errors, and does not save results when validation fails or a concurrent request conflicts. The example here releases the key when the handler raises, so a retry runs fresh. Both are defensible, but releasing is only safe when the side effect and the stored outcome commit together — otherwise a crash after the charge and before the store leaves an ambiguous key that either double-charges or locks the client out. Use the same transaction, an outbox, or a stale-`in_flight` recovery sweep.
- **Expire keys on a documented TTL.** Stripe removes API v1 keys after at least 24 hours and treats a reused key after removal as new. Keep the TTL at least as long as clients may retry (24 hours mirrors Stripe), clean up expired rows, and tell clients that retries after expiry execute again.
- **Scope keys to tenant and endpoint.** Uniqueness is per authenticated account (and typically per endpoint), so include the account id in the store key and never return a stored response to another tenant that guesses the same string. Idempotency does not replace authentication or rate limiting.
- **Use durable, shared storage for money.** A process-local dictionary like the example is for tests and single-process demos only. If the store can lose keys under memory pressure (Redis eviction, restart without persistence), a retry re-executes the operation; for payments prefer the database already holding the side effect or a durable store.
- **Instrument the outcomes.** Log key, fingerprint, outcome (`fresh`, `replay`, `conflict`), latency and handler call count. A rising conflict rate means a client bug or retry storm; a rising `fresh` count for repeats means keys are not reaching the store.
- **Test the matrix, including concurrency.** Same key and body twice → one handler call and an identical replay; same key, different body → 422 and no execution; two concurrent requests → one fresh, one 409; handler exception → key released and the retry fresh; after TTL → fresh; missing or oversized key → 400; replay is byte-identical.

## Dependencies
Python 3.10+ and the standard library (`dataclasses`, `typing`) for the example. In production: a shared atomic store (PostgreSQL unique constraint, Redis with persistence, DynamoDB) and canonical JSON serialisation for fingerprints.

## Examples

The HTTP behaviour the store models, with requests collapsed to one line each:

```text
POST /charges  Idempotency-Key: key-1  {"customer": 42, "amount": 100}  -> 201 {"charge_id": "ch_1"}  (fresh)
POST /charges  Idempotency-Key: key-1  {"customer": 42, "amount": 100}  -> 201 {"charge_id": "ch_1"}  (replay, handler not called)
POST /charges  Idempotency-Key: key-1  {"customer": 42, "amount": 200}  -> 422 key reused with a different request
POST /charges  Idempotency-Key: key-1  {"customer": 42, "amount": 100}  -> 409 request with this key is still in progress
POST /charges  Idempotency-Key: key-1  same body, 24 h + 1 s later      -> 201 {"charge_id": "ch_2"}  (fresh, key expired)
```

The store, `idempotency.py`: `run` returns `(status, body, outcome)` where outcome is `fresh`, `replay` or `conflict`, fingerprints are compared before anything runs, and an exception releases the key.

```python
from dataclasses import dataclass
from typing import Callable

TTL_SECONDS = 24 * 3600


@dataclass
class Entry:
    fingerprint: str
    status: str  # "in_flight" or "done"
    response: tuple[int, dict] | None = None
    created_at: float = 0.0


class IdempotencyStore:
    """Key -> response store for retry-safe writes; use an atomic shared store in production."""

    def __init__(self, ttl: float = TTL_SECONDS) -> None:
        self.ttl = ttl
        self._entries: dict[str, Entry] = {}

    def _live(self, key: str, now: float) -> Entry | None:
        entry = self._entries.get(key)
        if entry is not None and now - entry.created_at > self.ttl:
            del self._entries[key]
            return None
        return entry

    def run(self, key: str, fingerprint: str, now: float, handler: Callable[[], tuple[int, dict]]) -> tuple[int, dict, str]:
        """Return (status, body, outcome); outcome is fresh, replay or conflict."""
        entry = self._live(key, now)
        if entry is not None:
            if entry.fingerprint != fingerprint:
                return 422, {"error": "idempotency key reused with a different request"}, "conflict"
            if entry.status == "in_flight":
                return 409, {"error": "request with this idempotency key is still in progress"}, "conflict"
            assert entry.response is not None
            return entry.response[0], entry.response[1], "replay"
        self._entries[key] = Entry(fingerprint=fingerprint, status="in_flight", created_at=now)
        try:
            status, body = handler()
        except Exception:
            del self._entries[key]  # no outcome was stored: release the key so the retry can run
            raise
        self._entries[key].status = "done"
        self._entries[key].response = (status, body)
        return status, body, "fresh"


if __name__ == "__main__":
    store = IdempotencyStore()
    calls = 0

    def charge() -> tuple[int, dict]:
        global calls
        calls += 1
        return 201, {"charge_id": f"ch_{calls}"}

    def duplicate() -> tuple[int, dict]:
        raise AssertionError("a replay must not run the handler again")

    print(store.run("key-1", "charge:42:100", 0.0, charge))
    print(store.run("key-1", "charge:42:100", 5.0, charge))
    print(store.run("key-1", "charge:42:200", 6.0, charge))
    print("handler calls:", calls)

    def slow_refund() -> tuple[int, dict]:
        print("while in flight:", store.run("key-2", "refund:7", 1.0, duplicate)[:2])
        return 200, {"refund": "rf_1"}

    print("slow:", store.run("key-2", "refund:7", 1.0, slow_refund))
    print("after ttl:", store.run("key-1", "charge:42:100", 86401.0, charge))
    print("handler calls:", calls)
```

What `python idempotency.py` prints — one fresh charge, a replay with the same `charge_id`, a 422 conflict, a 409 while in flight, and a fresh charge after the 24-hour TTL:

```text
(201, {'charge_id': 'ch_1'}, 'fresh')
(201, {'charge_id': 'ch_1'}, 'replay')
(422, {'error': 'idempotency key reused with a different request'}, 'conflict')
handler calls: 1
while in flight: (409, {'error': 'request with this idempotency key is still in progress'})
slow: (200, {'refund': 'rf_1'}, 'fresh')
after ttl: (201, {'charge_id': 'ch_2'}, 'fresh')
handler calls: 2
```

The state table behind `run`:

```text
existing state         same fingerprint                       different fingerprint
none                   create in_flight, run handler (fresh)  create in_flight, run handler (fresh)
in_flight              409 Conflict                           422 Unprocessable Content
done                   replay stored status + body            422 Unprocessable Content
older than TTL (24 h)  deleted, treated as none (fresh)        deleted, treated as none (fresh)
handler raises         entry deleted, exception propagates     entry deleted, exception propagates
```

## Step-by-Step
1. List the non-idempotent write endpoints and document that they require `Idempotency-Key` (with a `400` when it is missing, as the IETF draft suggests) plus the key format and the 24-hour retention.
2. On the client, create the key when the logical action starts, persist it with the pending action, reuse it on every retry, and create a new key only for a new action.
3. On the server, validate the key (presence, length ≤ 255, printable characters), authenticate the caller, and compute the fingerprint from the account id, method, path and canonical body.
4. Atomically insert the key as `in_flight` in the shared store; if an entry already exists, return the replay, 409 or 422 according to the state table.
5. Run the handler so that the side effect and the stored outcome commit together (same database transaction, or an outbox record the relay finishes), then mark the entry `done` with status and body.
6. Return the fresh response; on later retries return the stored response unchanged. On an exception, apply the chosen failure policy and make sure stale `in_flight` entries are recovered rather than left forever.
7. Sweep expired keys, monitor `fresh`/`replay`/`conflict` rates, and run the test matrix including two concurrent workers against the real store before launch.

## Validation
- `python idempotency.py` exits 0 and prints the eight documented lines: `fresh`, `replay` with the same `charge_id`, the 422 conflict, `handler calls: 1`, the 409 printed while in flight, `slow: (200, {'refund': 'rf_1'}, 'fresh')`, the fresh `ch_2` after TTL and `handler calls: 2`.
- `IdempotencyStore.run` returns `fresh` once, `replay` for repeats with the same fingerprint, a 422 conflict for a different fingerprint and a 409 while an entry is `in_flight`; the handler is not called on replay or conflict.
- When the handler raises, the exception propagates and the key is released, so the next call runs fresh; after the 24-hour TTL (`now - created_at > 86400`) the same key executes fresh.
- The demo is single-process and in memory: it proves the state machine, not atomicity across workers or persistence. Verify those against the real store (unique constraint or `SET NX`) with a concurrent test, and note the demo stores status and body but not headers.

## Troubleshooting
- Duplicate charges under concurrency: two requests looked up the key before either inserted it; insert `in_flight` with an atomic create-if-absent before running the handler and treat the loser as 409 (or wait for the stored result).
- A retry after a timeout charges twice: the first attempt crashed after the side effect but before storing the result, and the key was released; commit the side effect and the result atomically and add a recovery sweep for stale `in_flight` keys.
- A key reused with a different body returns the old result: the fingerprint is not compared; hash the canonical body, store it with the key and return 422 on mismatch.
- Legitimate retries get 422: the client regenerated the key on retry, or the body serialisation changed between attempts (key order, whitespace, float formatting); persist the key and canonicalise before hashing.
- Replays stop working after a deploy or scale-out: the store is process memory or an evicting cache; move to durable shared storage.
- A client retries after a day and is charged again: the TTL expired; keep the TTL longer than the client retry window, document expiry and make clients retry within it.
- A tenant can replay another tenant's key: the lookup is not scoped to the account; include the account id in the store key and never return a response stored for another tenant.
- Every retry returns the first error even after the payload was fixed: an error was cached under the key; clients must use a new key after a terminal 4xx, or the policy should store only the outcomes you intend to replay.

## Primary Sources
- [IETF draft: The Idempotency-Key HTTP Header Field](https://datatracker.ietf.org/doc/html/draft-ietf-httpapi-idempotency-key-header) · [RFC 9110: HTTP Semantics (idempotent methods)](https://www.rfc-editor.org/rfc/rfc9110.html)
- [Stripe: Idempotent requests](https://docs.stripe.com/api/idempotent_requests) · [Stripe blog: Designing robust API retries with idempotency keys](https://stripe.com/blog/idempotency)
- [AWS Builders' Library: Making retries safe with idempotent APIs](https://aws.amazon.com/builders-library/making-retries-safe-with-idempotent-APIs/) · [Brandur: Idempotency keys](https://brandur.org/idempotency-keys) · [MDN: Idempotent](https://developer.mozilla.org/en-US/docs/Glossary/Idempotent)
