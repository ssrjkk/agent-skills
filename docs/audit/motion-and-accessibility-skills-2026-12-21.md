# Motion and accessibility skills, plus Windows test portability · 2026-12-21

Date: 2026-12-21. Scope: two new bilingual skills (`design/interface-motion`, `qa/accessibility-audit`), their specimens and tests, and three portability fixes in existing tests so the full suite runs on Windows.

## What was added

| Skill | What it gives | Runnable example |
| --- | --- | --- |
| `design/interface-motion` | Motion tokens by role (press 60–150 ms, exit 100–300 ms, enter/move 150–400 ms), easing by direction, anchored `transform-origin`, interruptible transitions, `allow-discrete` + `@starting-style`, reduced-motion path | `motion_audit.py` on `motion_tokens.txt` + `motion.css` + `index.html` bell panel that reverses mid-flight |
| `qa/accessibility-audit` | Static linter (lang, title, single h1, heading order, alt, labels including implicit ones, accessible names, positive tabindex, skip link), manual keyboard/zoom/screen-reader pass, findings table, WCAG 2.2 additions | `a11y_lint.py` + accessible `index.html` specimen (landmarks, skip link, labelled fields, captioned table, named icon buttons) |

All 25 primary-source URLs cited by the two skills returned HTTP 200 on 2026-12-21.

## Windows test portability fixes

| File | Problem | Fix | Before → after |
| --- | --- | --- | --- |
| `tests/test_academy_pilot.py` | Three `read_text()`/`write_text()` calls used the Windows default code page (cp1251) on UTF-8 files | Explicit `encoding="utf-8"` | 3 failed → 3 passed |
| `tests/test_devops_contract_skill_examples.py` | GitHub Actions, GitLab CI and Jenkins fixtures call `bash` / `sh`; Windows has only a failing WSL stub | `_shell_works()` probe; tests skip with a reason when no working shell exists | 6 failed → 6 skipped on Windows (still run on Linux CI) |
| `tests/test_wave2_mobile_desktop_slides_skill_examples.py` | Expo check ran a single `node -e '...'` line through `bash` | Use a working POSIX shell when present, otherwise run the parsed `node -e` command directly | 1 failed → 1 passed |

Full suite on this Windows host: **749 passed, 116 skipped, 0 failed** (before: 10 failed, 714 passed, 109 skipped).

## Evidence

| Check | Result |
| --- | --- |
| `validate --dir .claude/skills` | 129 skills, 0 errors, 0 warnings (info unchanged at 77) |
| `quality` | both new skills 100.0 on every dimension; library average 98.0 %; nothing below 90 % |
| `check_agent_interop.py` | 129/129 skills portable |
| `check_python_fences.py` | 202 fences compiled (EN 101, RU 101) |
| New tests | `tests/test_design_interface_motion_examples.py` (3 passed), `tests/test_qa_accessibility_audit_examples.py` (4 passed) |
| Chromium 158.0.8127.18 (Playwright, local) — motion | mid-open opacity 0.93 with a non-identity transform; second click mid-flight reversed the same transition (`aria-expanded="false"` immediately, settled `display: none`); triple click settled open with opacity 1 and `transform-origin: 24px 0px`; with reduced motion: `transform: none`, durations 0.08 s, panel visible |
| Chromium 158.0.8127.18 (Playwright, local) — accessibility | 320 and 1280 px: no horizontal overflow; first Tab lands on the skip link with a 3 px outline; Enter moves focus to `#main`; Tab from the email field reaches the digest checkbox; table buttons ≥ 44 px; no console errors |
| `pytest tests/` | 749 passed, 116 skipped, 0 failed in 45 s |
| `ruff check src tests` | passed |
| `mypy src tests` | only the 2 pre-existing Windows-only `killpg` errors |
| `catalog`, `sync_readme --check`, `sync_npm --check`, `build_docs.py`, `check_site_consistency.py` | in sync; 129 skills, 20 domains, all pages valid |

## What was not verified

- No screen-reader session (NVDA, VoiceOver, Orca) was run; the accessibility specimen is checked statically and with keyboard focus in Chromium only.
- Motion was inspected through computed styles at a few instants, not through a frame-by-frame recording or on a physical device; no frame-rate claim is made.
- Non-Chromium browsers were not exercised; the specimen relies on `@starting-style` and `allow-discrete` support.
- Neither skill claims WCAG conformance; both are audits and specimens.

## Кратко по-русски

Добавлены два двуязычных skill: `design/interface-motion` (токены движения по ролям, easing по направлению, `transform-origin` у якоря, прерываемые переходы через `allow-discrete` и `@starting-style`, путь для reduced motion) и `qa/accessibility-audit` (статический линтер по HTML, ручной чек-лист с клавиатурой, масштабом и скринридером, таблица находок, дополнения WCAG 2.2). В Chromium 158 проверено: панель уведомлений разворачивается из якоря `24px 0px`, второй клик на полпути разворачивает тот же переход, при reduced motion остаётся короткая смена прозрачности; в образце доступности первый Tab попадает на ссылку пропуска с видимым контуром, Enter переводит фокус на `#main`. Заодно исправлена переносимость тестов на Windows: явный UTF-8 в `test_academy_pilot.py`, проверка работоспособности `bash`/`sh` перед shell-фикстурами и прямой запуск `node -e` для Expo-примера. Полный `pytest` теперь зелёный: **749 passed, 116 skipped, 0 failed**. Не проверялись: скринридеры, другие браузеры, покадровая запись анимации и реальные устройства.
