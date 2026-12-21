# Localization, ADR and data-quality skills · 2026-12-21

Date: 2026-12-21. Scope: three new bilingual skills across three domains — `frontend/i18n-audit`, `engineering/adr`, `data/data-quality-gates` — each with a dependency-free checker, fixtures and tests.

## What was added

| Skill | What it gives | Runnable example |
| --- | --- | --- |
| `frontend/i18n-audit` | Key parity across locales, placeholder parity, plural shape (object vs string) and CLDR plural categories for en / ru / ar, flattened nested namespaces | `i18n_lint.py en.json ru.json`: 5 findings on the defective pair, `Catalogs OK` after fixes |
| `engineering/adr` | Numbered `NNNN-kebab-case.md` records, status lifecycle, required sections, ISO dates, contiguity and bidirectional supersession links | `adr_lint.py adr/`: 4 findings on the draft set, `ADRs OK` after the documented fixes |
| `data/data-quality-gates` | Schema, types, key uniqueness, allowed values, ranges, referential integrity and freshness against an explicit as-of date | `quality_gate.py orders.csv customers.csv 2026-12-21`: 6 row-level findings on the weak extract, `Data quality gate OK (5 rows)` on the clean one |

All three follow the library format: EN + RU editions with identical code blocks, primary sources checked live on 2026-12-21 (one 404 SRE Book path was replaced with the working data-integrity page).

## Evidence

| Check | Result |
| --- | --- |
| `validate --dir .claude/skills` | 138 skills, 0 errors, 0 warnings (info unchanged at 77) |
| `quality` | all three new skills 100.0 on every dimension; library average 98.1 %; nothing below 90 % |
| `check_agent_interop.py` | 138/138 skills portable |
| `check_python_fences.py` | 226 fences compiled (EN 113, RU 113) |
| New tests | `tests/test_frontend_i18n_audit_examples.py` (4 passed), `tests/test_engineering_adr_examples.py` (4 passed), `tests/test_data_quality_gates_examples.py` (3 passed) |
| Localization linter | weak pair exits 1 with missing key, extra key, placeholder mismatch, plural shape and missing `many`; fixed catalog exits 0 with `Catalogs OK`; the fixed JSON printed in the skill parses and equals the tested catalog; placeholder rename, unknown locale and extra plural category edge cases covered |
| ADR validator | draft set exits 1 with title prefix, missing section, sequence gap `0003` and supersession mismatch; after renaming, fixing the heading, adding the section and updating `0002` to `superseded by 0003` it exits 0 with `ADRs OK`; README is ignored, bad filename, bad date, empty section and broken statuses are flagged |
| Data quality gate | weak extract exits 1 with duplicate key, orphan customer, non-numeric amount, out-of-range amount, unknown status and stale freshness; clean extract exits 0 with `Data quality gate OK (5 rows)`; missing columns stop before row checks, empty file and bad date covered |
| Catalog, README, npm, docs | 138 skills, 20 domains; README and npm snapshot in sync; site consistent; `docs/index.html` under the 300 KB budget |

## What was not verified

- The localization linter checks catalog structure only; translation quality, tone, context, pseudo-localization rendering and right-to-left layout were not exercised in a browser.
- The ADR validator checks form and cross-references; it does not judge whether a decision record is honest or useful.
- The data-quality gate runs on small CSV fixtures with `float` amounts; production money checks, large files, database sources, volume-anomaly detection and orchestrator wiring were not exercised.

## Кратко по-русски

Добавлены три двуязычных skill в разные домены: `frontend/i18n-audit` (линтер каталогов локализации: пропавшие и лишние ключи, несовпадения плейсхолдеров, форма множественного числа и категории CLDR для en/ru/ar), `engineering/adr` (валидатор архитектурных решенческих записей: нумерация без пропусков, заголовки, статусы, даты, обязательные секции и двусторонние ссылки замены) и `data/data-quality-gates` (гейт качества CSV: схема, уникальность, допустимые значения, диапазоны, ссылочная целостность и свежесть на явную дату отсчёта). Все проверки выполнены на парных фикстурах «дефект → исправление» и покрыты 11 тестами; ссылки первоисточников проверены вживую. Валидация: 138 skill, 0 ошибок и 0 предупреждений, у всех трёх — 100 % качества. Не проверялись: качество перевода и RTL в браузере, честность самих ADR и гейт на больших файлах и деньгах через `Decimal`.
