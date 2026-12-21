# Mutation testing, schema migrations and supply-chain skills · 2026-12-21

Date: 2026-12-21. Scope: three new bilingual skills across three domains — `qa/mutation-testing`, `database/schema-migrations`, `security/supply-chain` — each with a dependency-free checker or harness, fixtures and tests.

## What was added

| Skill | What it gives | Runnable example |
| --- | --- | --- |
| `qa/mutation-testing` | Mutation score (killed / total), operator selection by `tokenize` (strings and comments skipped), survivor triage (missing assertion, equivalent mutant, dead code) | `mutate.py` on `cart.py` + `test_cart.py`: 75 % → add boundary assertions → 100 % |
| `database/schema-migrations` | Expand / migrate / contract phases, append-only migrations, recorded `schema_migrations`, one transaction per migration, rollback and backfill rehearsal, lock and DDL notes for PostgreSQL/MySQL/SQLite | `migrate.py` + `check_migrate.py` on SQLite (`sqlite3` stdlib) |
| `security/supply-chain` | Pinned hashes, one HTTPS index, immutable direct references, CI actions pinned by SHA, least-privilege tokens, SBOM, provenance and typosquatting hygiene | `requirements_audit.py` on weak (8 findings) and hardened (`Requirements OK`) deploy files |

All three follow the library format: EN + RU editions with identical code blocks, four fences each, primary sources checked live on 2026-12-21 (a 404 Flyway path was replaced with the working documentation root).

With 135 skills the catalog index reached 304,157 bytes and broke the 300 KB first-document budget in `tests/test_release_contract.py`. `scripts/build_docs.py` now keeps index cards lean: the per-card code preview and the repeated per-card quality tooltip moved out of the index (previews stay on each skill page). `docs/index.html` is now 273,338 bytes, leaving about 26 KB of headroom; the site consistency check and the release contract tests pass.

## Evidence

| Check | Result |
| --- | --- |
| `validate --dir .claude/skills` | 135 skills, 0 errors, 0 warnings (info unchanged at 77) |
| `quality` | all three new skills 100.0 on every dimension; library average 98.1 %; nothing below 90 % |
| `check_agent_interop.py` | 135/135 skills portable |
| `check_python_fences.py` | 220 fences compiled (EN 110, RU 110) |
| New tests | `tests/test_qa_mutation_testing_examples.py` (3 passed), `tests/test_database_schema_migrations_examples.py` (5 passed), `tests/test_security_supply_chain_examples.py` (4 passed) |
| Mutation harness | baseline tests pass; first `mutate.py` run exits 1 with `survived line 11: return subtotal >= 5000 or member -> return subtotal > 5000 or member` and `mutation score: 3/4 = 75%`; after adding `5000` / `4999` boundary assertions it prints `mutation score: 4/4 = 100%` and exits 0; strings and comments are never mutated; working files stay unchanged |
| Migration runner | `migrate.py app.db` applies three migrations and prints `pending: none`; the second run prints `applied: none`; the rehearsal backfills `ada`, enforces the plan CHECK constraint, and a failing migration rolls back completely leaving the broken migration pending |
| Requirements auditor | weak fixture exits 1 with eight findings (`unpinned`, `missing-hash`, `mutable-source`, `editable-install`, `trusted-host`, `extra-index`); hardened fixture exits 0 with `Requirements OK`; markers, archive `#sha256=` and 40-char commit pins pass |
| Catalog, README, npm, docs | 135 skills, 20 domains; README and npm snapshot in sync; site consistent; `docs/index.html` 273,338 bytes (budget 300,000) |
| Full suite after the index change | 773 passed, 116 skipped, 0 failed; `ruff check src tests` passed; official skills-ref 135 EN + 135 RU; npm test 14/14 |

## What was not verified

- Mutation testing is exercised on a five-operator teaching harness with one unittest module; it is not a replacement for PIT, Stryker, mutmut or cosmic-ray on a real codebase, and no equivalent-mutant detection is implemented.
- Migrations are verified on SQLite only; lock timeouts, concurrent index builds and non-transactional DDL on MySQL/PostgreSQL are documented guidance, not executed here.
- The supply-chain auditor checks one requirements format; it does not scan for vulnerabilities, parse npm/Go/Rust lock files or verify SBOMs, provenance or CI workflow files.

## Кратко по-русски

Добавлены три двуязычных skill в разные домены: `qa/mutation-testing` (mutation score и харнесс на `tokenize`, который находит выжившего мутанта границы `>=` → `>` и поднимает оценку с 75 % до 100 % после добавления проверок 5000/4999), `database/schema-migrations` (фазы expand/migrate/contract, таблица версий, идемпотентный повтор, бэкфилл и полный откат упавшей миграции на SQLite) и `security/supply-chain` (аудитор requirements: пины, хеши, запрет extra-index/trusted-host/editable, неизменяемые ссылки; чек-лист по CI SHA, permissions, SBOM и провенансу). Валидация: 135 skill, 0 ошибок и 0 предупреждений, у всех трёх — 100 % качества, 12 новых тестов. Не проверялись: промышленные фреймворки мутаций, DDL и блокировки PostgreSQL/MySQL вживую и сканирование уязвимостей зависимостей.
