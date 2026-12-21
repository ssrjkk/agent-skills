# Release versioning, app-store compliance and spaced-repetition skills · 2026-12-21

Date: 2026-12-21. Scope: three new bilingual skills across three domains — `engineering/release-versioning`, `mobile/app-store-compliance`, `education/spaced-repetition` — each with a dependency-free script, fixtures and tests.

## What was added

| Skill | What it gives | Runnable example |
| --- | --- | --- |
| `engineering/release-versioning` | SemVer bump from Conventional Commit subjects, breaking-change precedence, grouped changelog for users, skipping non-conventional lines | `release_bump.py 1.4.2 commits.txt`: `next: 2.0.0 (major)` with Breaking / Features / Fixes / Performance sections |
| `mobile/app-store-compliance` | Release linter for `AndroidManifest.xml` (debuggable, cleartext traffic, allowBackup, exported components without permission) and `Info.plist` (ATS arbitrary loads, empty usage descriptions, missing export-compliance answer) | `release_lint.py`: 8 findings on the draft manifest and plist, `Release settings OK` after the fixes |
| `education/spaced-repetition` | SM-2 scheduler: ease factor with 1.3 floor, intervals 1 / 6 / round(previous × ease), lapse reset, honest 0–5 grading, leech and FSRS notes | `scheduler.py`: deterministic 7-review simulation from 2026-01-01 (intervals 1, 6, 16, 43 days, a lapse, then 1 and 6 again) |

All three follow the library format: EN + RU editions with identical code blocks; all 17 primary-source URLs returned HTTP 200 on 2026-12-21.

`scripts/build_docs.py` index cards no longer render the per-card metrics strip (blocks, sections, lines): with 147 skills `docs/index.html` had reached 289,420 bytes, about 10 KB below the 300 KB first-document budget. Removing the strip brings the page to 275,508 bytes (about 24 KB of headroom) while the structure score, tags and search stay on each card; the release contract and site tests pass.

## Evidence

| Check | Result |
| --- | --- |
| `validate --dir .claude/skills` | 147 skills, 0 errors, 0 warnings (info unchanged at 77) |
| `quality` | all three new skills 100.0 on every dimension; library average 98.3 %; nothing below 90 % |
| `check_agent_interop.py` | 147/147 skills portable |
| `check_python_fences.py` | 244 fences compiled (EN 122, RU 122) |
| New tests | `tests/test_engineering_release_versioning_examples.py` (3 passed), `tests/test_mobile_app_store_compliance_examples.py` (3 passed), `tests/test_education_spaced_repetition_examples.py` (3 passed) |
| Release bump | documented 9-line output matched; patch bump for a fix with two skipped non-conventional lines; no bump for docs/chore/refactor/ci/test; major/minor/patch rules, invalid versions and changelog grouping covered |
| Release linter | 8 findings on the draft; fixed manifest and plist pass; missing `<application>`, short usage description, non-boolean export answer, provider without permission and permission-guarded service covered |
| Scheduler | 8-line simulation matched; immutable cards; grade 5 = +0.10, 4 = 0, 3 = −0.14; grades 0–2 lapse with ease unchanged; ease floors at 1.3 after repeated grade-3 reviews; invalid grades raise `ValueError` |
| Catalog, README, npm, docs | 147 skills, 20 domains; README and npm snapshot in sync; site consistent; `docs/index.html` 275,508 bytes (budget 300,000) |
| Full suite and gates | 814 passed, 116 skipped, 0 failed; `ruff check src tests` passed; `mypy` only the 2 pre-existing Windows-only `killpg` errors; official skills-ref 147 EN + 147 RU; npm test 14/14 |

## What was not verified

- The release helper reads one-line subjects only; `BREAKING CHANGE:` footers, pre-release suffixes, git tag creation and artifact verification were not executed.
- The mobile linter checks static manifest and plist settings; merged manifests from real Android Gradle builds, privacy manifests, Data safety forms and App Review outcomes were not exercised.
- The SM-2 simulation checks scheduling arithmetic only; learning outcomes, retention targets and FSRS comparison were not measured, and memory/queue limits for large decks were not tested.

## Кратко по-русски

Добавлены три двуязычных skill в разные домены: `engineering/release-versioning` (SemVer-повышение по Conventional Commits, breaking-записи первыми, changelog по разделам, пропуск неконвенциональных строк), `mobile/app-store-compliance` (линтер релизных `AndroidManifest.xml` и `Info.plist`: debuggable, cleartext-трафик, allowBackup, экспортируемые компоненты без разрешения, ATS, пустые описания разрешений, экспортный контроль) и `education/spaced-repetition` (планировщик SM-2: ease с полом 1.3, интервалы 1/6/round(prev × ease), сброс при срыве, детерминированная симуляция из 7 повторений). Валидация: 147 skill, 0 ошибок и 0 предупреждений, у всех трёх — 100 % качества, 9 новых тестов. Не проверялись: футеры `BREAKING CHANGE:`, реальные Gradle-манифесты и формы приватности, учебные результаты и сравнение с FSRS.
