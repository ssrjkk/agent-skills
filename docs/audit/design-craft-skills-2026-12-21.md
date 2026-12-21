# Design craft skills: UI states, forms, typography scale and dark mode · 2026-12-21

Date: 2026-12-21. Scope: four new bilingual design skills that close the gaps named by the 2026 minimal stack: `design/ui-states-audit`, `design/form-ux-audit`, `design/typography-scale`, `design/dark-mode-tokens`, with runnable specimens and tests.

## What was added

| Skill | What it gives | Runnable example |
| --- | --- | --- |
| `design/ui-states-audit` | Ten-state matrix for a data-bearing region (loading, refreshing, three empty states, no results, error, offline, partial, success, long content), a state gate and a specimen | `state_gate.py` on `states.txt` + `index.html` state switcher |
| `design/form-ux-audit` | Field contract (labels, autofill tokens, input modes), validation timing, error summary, pending state | `fields.py` validator and audit + `index.html` registration form |
| `design/typography-scale` | Six-step fluid `clamp()` scale anchored at 320 and 1280 px, measure, wrapping, font loading rules | `scale.py` generator and audit + `scale.css` + `index.html` article |
| `design/dark-mode-tokens` | Eleven semantic tokens with `light-dark()` pairs, contrast audit, system-first toggle saved before first paint | `theme_check.py` contrast audit + `theme.css` + `index.html` toggle |

All four follow the library format: EN + RU editions with identical code blocks, at least four fences, primary sources verified on 2026-12-21.

## Evidence

| Check | Result |
| --- | --- |
| `validate --dir .claude/skills` | 127 skills, 0 errors, 0 warnings (info count unchanged at 77) |
| `quality` | all four new skills 100.0 on every dimension; library average 98.0 %; no skill below 90 % |
| `check_agent_interop.py` | 127/127 skills portable |
| `check_python_fences.py` | 198 fences compiled (EN 99, RU 99) |
| `tests/test_design_craft_skill_examples.py` | 8 passed: EN/RU fence parity, state gate accepts the matrix and names missing states, form validator and field audit, typography generator equals stylesheet and passes audit, dark-mode audit passes and catches broken pairs, HTML hooks present |
| Chromium 158.0.8127.18 (Playwright, local) | states: panel height 336 px in every state at 320 and 1280 px (delta 0), `aria-busy` toggles, alert visible, arrow keys move the radio group, buttons at least 44 px; form: summary focused with two links, typed answer kept after a failed submit, blur/input timing, pending button and status announcement; typography: body 17 → 19 px and h1 40 → 72 px between 320 and 1280 px, `text-wrap: balance`, `overflow-wrap: anywhere`, no horizontal overflow; dark mode: system preference applied, toggle switches tokens and `aria-pressed`, choice survives reload |
| Upstream source verification | 30 WCAG/MDN/WHATWG URLs checked live; two MDN paths changed and the canonical URLs were used (`prefers-color-scheme`, `light-dark()`) |
| Catalog, README, npm, docs | 127 skills, 20 domains; README and npm snapshot in sync; 127 skill pages; site consistent |

## What was not verified

- No screen-reader session (NVDA, VoiceOver) was run; live-region behavior is checked by attributes and roles only.
- Focus rings, status colors and disabled states were verified by computed contrast pairs, not by a manual visual review of every state.
- Only Chromium was exercised; no Firefox, Safari, forced-colors or 200 % zoom rendering was measured.
- The specimens are smoke examples, not claims of WCAG conformance.

## Pre-existing failures

The same ten environmental failures as on untouched `origin/main` remain in the full suite (three `charmap` decoding failures in `test_academy_pilot.py`, six `bash`-dependent devops fixture tests, one WSL-dependent Expo test). None are caused by these skills.

## Кратко по-русски

Добавлены четыре двуязычных design-skill: `design/ui-states-audit` (матрица из десяти состояний, гейт состояний), `design/form-ux-audit` (контракт полей, момент валидации, сводка ошибок, ожидание), `design/typography-scale` (плавная шкала `clamp()` с генератором и аудитом) и `design/dark-mode-tokens` (семантические токены, `light-dark()`, аудит контраста обеих тем). Валидация: 127 skill, 0 ошибок и 0 предупреждений, у всех четырёх — 100 % качества. В Chromium 158 проверены образцы: панель состояний держит высоту 336 px без скачков на 320 и 1280 px, форма сохраняет ответы и переводит фокус на сводку ошибок, шкала даёт 17→19 px для текста и 40→72 px для заголовка, тёмная тема следует системе, переключается и переживает перезагрузку. Не проверялись: скринридеры, другие браузеры, forced-colors и масштаб 200 %.
