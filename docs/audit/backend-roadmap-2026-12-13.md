# Backend roadmap: curriculum review

Reviewed December 13, 2026 UTC. Scope: all five parts and both languages of the
[Python backend roadmap](../roadmaps/backend.html). Each part now ends with
something a learner can show. The old “16 modules / 5 projects” headline
did not match the structure, and fixed career milestones were not backed
by evidence.

| Part | Corrections and exit criteria |
| --- | --- |
| I. Foundation | Reproducible environment, validated inputs, pytest fixtures and parameterized cases. Finish a CLI with a failing-input test and usable README. [pytest fixture guidance](https://docs.pytest.org/en/stable/how-to/fixtures.html). |
| II. HTTP API | Pick one framework first, distinguish authentication from authorization, model database constraints before tuning, and separate liveness from readiness. Public deployment is not required. Compare the [FastAPI/REST lab evidence](backend-contract-2026-12-13.md), [HTTP semantics](https://www.rfc-editor.org/rfc/rfc9110.html), [PostgreSQL query plans](https://www.postgresql.org/docs/current/using-explain.html), and [Kubernetes probe semantics](https://kubernetes.io/docs/concepts/workloads/pods/probes/). |
| III. Reliability | Distinguish blocking I/O from asynchronous I/O, use separate SQLAlchemy sessions for concurrent tasks, test storage and HTTP contracts separately, and carry out one recovery drill. [FastAPI concurrency](https://fastapi.tiangolo.com/async/), [asyncio development](https://docs.python.org/3/library/asyncio-dev.html#running-blocking-code), [SQLAlchemy concurrency model](https://docs.sqlalchemy.org/en/20/orm/session_basics.html#is-the-session-thread-safe-is-asyncsession-safe-to-share-in-concurrent-tasks). |
| IV. Portfolio | Replace calendar-based employment readiness with a reproducible demo, a failing test that caught a bug and a written tradeoff. The review does not predict a hiring outcome. |
| V. Advanced operations | A database commit and broker publish are not one atomic transaction. Outbox atomically records the business operation and its pending event in the database; a separate relay publishes later. Retries can duplicate delivery. Also distinguish a replica from a backup, measure recovery in a drill instead of promising 30 seconds and zero lost writes, and treat 10k RPS as a workload parameter, not a benchmark result. [AWS outbox sample and pattern notes](https://github.com/aws-samples/transactional-outbox-pattern), [PostgreSQL PITR](https://www.postgresql.org/docs/current/continuous-archiving.html), [PostgreSQL lock timeout](https://www.postgresql.org/docs/current/runtime-config-client.html#GUC-LOCK-TIMEOUT). |

## What was actually run

`python -m pytest -q tests/test_backend_outbox_fixture.py` verifies that a
failed order transaction writes neither row, a relay interruption after
delivery causes a duplicate on retry, and a consumer applying deduplication
and its projection in one transaction applies the result once. The sample
uses SQLite and an in-memory transport, not PostgreSQL or Kafka.

The browser check switches the five-stage page between English and Russian
and verifies the first two practice links. No workload, production
recovery, learning outcome or job-readiness claim was measured. The Library
records this as a content review, not execution of the full roadmap.
