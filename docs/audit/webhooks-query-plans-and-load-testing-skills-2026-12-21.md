# Webhooks, query plans and load-testing skills · 2026-12-21

Date: 2026-12-21. Scope: three new bilingual skills across three domains — `backend/webhooks`, `database/query-plans`, `qa/load-testing` — each with a dependency-free helper script, fixtures and tests.

## What was added

| Skill | What it gives | Runnable example |
| --- | --- | --- |
| `backend/webhooks` | HMAC-SHA256 signatures over `timestamp.body`, constant-time verification with tolerance, secret rotation via multiple `v1` signatures, at-least-once receiver rules, retry classification and full-jitter backoff, dead-letter path | `webhook_security.py`: valid / tampered / stale / rotating checks, jittered delays, status map |
| `database/query-plans` | Reading `EXPLAIN QUERY PLAN` nodes (SQLite) and equivalents in PostgreSQL and MySQL, composite index order, sargable predicates, covering and partial indexes, keyset pagination, N+1 | `plan_audit.py`: 5 000 rows, scan + temp B-tree before the index, covering-index seek after, wrapped predicate still scanning |
| `qa/load-testing` | Open vs closed workload models, coordinated omission, nearest-rank percentiles from raw samples, error budgets and SLO thresholds | `load_report.py` on slow samples (3 breaches, exit 1) and clean samples (`SLO OK`, exit 0) |

All three follow the library format: EN + RU editions with identical code blocks and primary sources checked live on 2026-12-21.

## Evidence

| Check | Result |
| --- | --- |
| `validate --dir .claude/skills` | 141 skills, 0 errors, 0 warnings (info unchanged at 77) |
| `quality` | all three new skills 100.0 on every dimension; library average 98.2 %; nothing below 90 % |
| `check_agent_interop.py` | 141/141 skills portable |
| `check_python_fences.py` | 232 fences compiled (EN 116, RU 116) |
| New tests | `tests/test_backend_webhooks_examples.py` (3 passed), `tests/test_database_query_plans_examples.py` (4 passed), `tests/test_qa_load_testing_examples.py` (4 passed) |
| Webhook helpers | demo output matches the documented six lines; tolerance boundary 300 s accepted and 301 s rejected both ways; tampered body, wrong secret, unknown version prefix and non-numeric timestamp rejected; dual signatures accepted for rotation; retry delays stay within `[0, min(cap, base × 2^attempt)]`, deterministic per seed and capped at 3600 s |
| Query-plan audit | printed plans match the documented four lines: `SCAN` + `USE TEMP B-TREE FOR ORDER BY` before, `USING COVERING INDEX` seek after, `substr` predicate not a seek, range predicate uses the index; `index_used` rejects full table and full index scans and accepts only seeks |
| Load report | slow samples: p50 95 ms, p95 1500 ms, p99 2200 ms, error rate 5 %, three breaches, exit 1; clean samples: p95 500 ms, p99 550 ms, `SLO OK`, exit 0; 4xx responses are not counted as server errors; nearest-rank edge cases covered |
| Catalog, README, npm, docs | 141 skills, 20 domains; README and npm snapshot in sync; site consistent; `docs/index.html` under the 300 KB budget |

## What was not verified

- Webhook helpers cover signing, verification and retry classification only; queues, dead-letter storage, secret managers and real HTTP delivery were not exercised.
- Query-plan evidence comes from SQLite in memory; PostgreSQL and MySQL plan nodes are documented for reading but were not executed, and elapsed time was not measured.
- The load report analyses static sample files; no live load generator (k6, Locust, Gatling), server metrics or sustained runs were executed.

## Кратко по-русски

Добавлены три двуязычных skill в разные домены: `backend/webhooks` (подпись HMAC-SHA256 по `timestamp.body`, проверка за константное время с допуском, ротация секретов двойной подписью, классификация повторов, полный джиттер и dead-letter), `database/query-plans` (чтение планов `EXPLAIN QUERY PLAN`, порядок столбцов составного индекса, sargable-предикаты, покрывающие и частичные индексы, keyset-пагинация, N+1; пример на 5 000 строках показывает скан до индекса и покрывающий поиск после) и `qa/load-testing` (открытая и закрытая модели нагрузки, coordinated omission, перцентили по ближайшему рангу, бюджет ошибок и SLO; медленная выборка даёт три нарушения, чистая — `SLO OK`). Валидация: 141 skill, 0 ошибок и 0 предупреждений, у всех трёх — 100 % качества, 11 новых тестов. Не проверялись: реальная доставка вебхуков и очереди, планы PostgreSQL/MySQL вживую, живые генераторы нагрузки.
