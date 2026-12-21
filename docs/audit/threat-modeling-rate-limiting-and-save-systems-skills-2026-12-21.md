# Threat modeling, rate limiting and save-system skills · 2026-12-21

Date: 2026-12-21. Scope: three new bilingual skills across three domains — `security/threat-modeling`, `backend/rate-limiting`, `gamedev/save-systems` — each with a dependency-free script, fixtures and tests.

## What was added

| Skill | What it gives | Runnable example |
| --- | --- | --- |
| `security/threat-modeling` | STRIDE questions per trust boundary, a JSON threat model (assets, boundaries, threats with owner, mitigation or accepted risk with review date) and a validator for shape and coverage | `threat_model_lint.py`: 8 findings on the draft invoice-portal model, `Threat model OK` after the documented fixes |
| `backend/rate-limiting` | Token bucket with lazy refill (O(1) state, clock-rollback safe) and exact sliding-window log, key and algorithm selection, atomic counters, `429` with accurate `Retry-After` | `rate_limit.py`: 3-request burst, exact retry waits (`1.0`, `0.5`), key isolation, window `[True, True, False, True, True, True]` |
| `gamedev/save-systems` | Versioned envelope (`version`, `checksum`, `payload`), canonical checksum, atomic write (temp + fsync + `os.replace`), forward-only migration, tamper and future-version refusal | `save_system.py`: v1 → v2 migration, round-trip, tampered checksum error, future version refused, zero temp files left |

All three follow the library format: EN + RU editions with identical code blocks; primary sources were checked live (four links were replaced with working alternatives: the Shostack GitHub repo which returned 404, Cloudflare which returned 403, the Microsoft GDK save page which returned 404, and the unreachable gameprogrammingpatterns.com).

## Evidence

| Check | Result |
| --- | --- |
| `validate --dir .claude/skills` | 144 skills, 0 errors, 0 warnings (info unchanged at 77) |
| `quality` | all three new skills 100.0 on every dimension; library average 98.2 %; nothing below 90 % |
| `check_agent_interop.py` | 144/144 skills portable |
| `check_python_fences.py` | 238 fences compiled (EN 119, RU 119) |
| New tests | `tests/test_security_threat_modeling_examples.py` (3 passed), `tests/test_backend_rate_limiting_examples.py` (3 passed), `tests/test_gamedev_save_systems_examples.py` (4 passed) |
| Threat-model validator | draft exits 1 with 8 findings (empty mitigation T4, open T5, unknown boundary T6, unknown asset T7, invalid stride T8, accepted T9 without review date, boundary without threats, missing STRIDE letter); fixed model passes with `Threat model OK`; duplicate ids, placeholder mitigations, bad review dates, bad statuses and empty models covered |
| Rate limiters | demo output matches eight documented lines; bucket caps refill at capacity, never mints tokens on a backwards clock, charges multi-token cost; sliding window frees a slot exactly at the boundary and isolates keys |
| Save system | demo output matches five lines; checksum is key-order independent; missing envelope fields, truncated JSON and unknown old versions raise `ValueError`; an unserialisable payload fails before touching the previous file; no `.tmp` files remain |
| Catalog, README, npm, docs | 144 skills, 20 domains; README and npm snapshot in sync; site consistent; `docs/index.html` 285,278 bytes (budget 300,000) |
| Full suite and gates | 805 passed, 116 skipped, 0 failed; `ruff check src tests` passed; `mypy` only the 2 pre-existing Windows-only `killpg` errors; official skills-ref 144 EN + 144 RU; npm test 14/14 |

One pre-existing flake was fixed while running the gate: `tests/test_property.py::test_guide_renderer_never_leaks_raw_markup` reloaded `scripts/build_docs.py` for every generated example, which occasionally crossed Hypothesis's 200 ms deadline under load (`FlakyFailure`). The module is now loaded once per session; the file runs in about 1.6 s instead of 13–23 s and the deadline flake is gone.

## What was not verified

- The threat-model validator checks form and coverage only; it does not verify that described controls exist in code or infrastructure.
- Rate limiters run in-process; atomic shared counters (Redis/Lua), real `429` headers on the wire and load behaviour were not exercised.
- The save system was tested on a local filesystem with Python; cloud saves, slot rotation UI, power-loss behaviour and large-world incremental saves were not exercised.

## Кратко по-русски

Добавлены три двуязычных skill в разные домены: `security/threat-modeling` (вопросы STRIDE на каждую границу, JSON-модель угроз с владельцем, мерой защиты или принятым риском с датой пересмотра, валидатор на 8 находок в черновике), `backend/rate-limiting` (token bucket с ленивым пополнением и защитой от отката часов, точное скользящее окно, выбор ключа и алгоритма, 429 с точным Retry-After) и `gamedev/save-systems` (конверт с версией и каноническим checksum, атомарная запись temp + fsync + os.replace, миграция только вперёд v1 → v2, отказ при подмене и будущей версии). Все проверки выполнены на фикстурах «дефект → исправление» и покрыты 10 тестами. Валидация: 144 skill, 0 ошибок и 0 предупреждений, у всех трёх — 100 % качества. Не проверялись: реальное существование контролов из модели угроз, распределённые счётчики и живые 429, облачные сохранения и потеря питания.
