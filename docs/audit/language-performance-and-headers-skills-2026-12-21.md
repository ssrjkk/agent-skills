# Plain language, web performance and security headers skills · 2026-12-21

Date: 2026-12-21. Scope: three new bilingual skills across three domains — `communications/plain-language`, `frontend/web-performance`, `security/security-headers` — with deterministic checkers, fixtures and tests.

## What was added

| Skill | What it gives | Runnable example |
| --- | --- | --- |
| `communications/plain-language` | Controlled-language editing rules (sentence length, passive voice, nominalizations, vague words, ambiguous "should") and a deterministic linter | `plain_language.py` on `before.txt` (6 findings) and `after.txt` (`Plain language OK`) |
| `frontend/web-performance` | Core Web Vitals budgets (p75 LCP ≤ 2.5 s, INP ≤ 200 ms, CLS ≤ 0.1), supporting budgets, static weight audit and a manual field-data checklist | `page_audit.py` on a 2-image specimen + summary line |
| `security/security-headers` | Baseline response headers, HSTS, strict CSP with nonces, cookie flags, CORS allowlist, version-banner removal and a header auditor | `header_audit.py` on weak (15 findings) and hardened (`Headers OK`) response fixtures |

All three follow the library format: EN + RU editions with identical code blocks, at least four fences, and primary sources checked live on 2026-12-21 (one stale MDN path for the `loading` attribute was replaced with the Lazy loading page).

## Evidence

| Check | Result |
| --- | --- |
| `validate --dir .claude/skills` | 132 skills, 0 errors, 0 warnings (info unchanged at 77) |
| `quality` | all three new skills 100.0 on every dimension; library average 98.1 %; nothing below 90 % |
| `check_agent_interop.py` | 132/132 skills portable |
| `check_python_fences.py` | 208 fences compiled (EN 104, RU 104) |
| New tests | `tests/test_communications_plain_language_examples.py` (4 passed), `tests/test_frontend_web_performance_examples.py` (4 passed), `tests/test_security_headers_examples.py` (4 passed) |
| Plain-language linter | `before.txt` exits 1 with sentence-length 27 words, passive-voice, nominalization, ambiguous-should and vague-word; `after.txt` exits 0 with `Plain language OK`; `max_words=20` flags a 23-word sentence |
| Weight audit | specimen exits 0: `images: 2, lazy or LCP-prioritized: 2, third-party origins: 0`; broken markup flags blocking-script, font-preload-cors, preload-image, img-dimensions, img-lazy, img-lcp and iframe-lazy; defer/async/module scripts and lazy iframes are accepted |
| Header audit | weak fixture exits 1 with 15 findings across missing headers, HSTS, referrer policy, CSP, info leaks, CORS and cookie flags; hardened fixture exits 0 with `Headers OK` |
| Chromium 158.0.8127.18 (Playwright, local) | performance specimen at 320 and 1280 px: deferred `app.js` sets the status text, hero image loads at natural width 640 with `fetchpriority="high"` and no lazy attribute, second image and iframe are lazy, no horizontal overflow, no console errors |
| Catalog, README, npm, docs | 132 skills, 20 domains; README and npm snapshot in sync; site consistent |

## What was not verified

- No real-world readability study was run for `plain-language`; the linter is a deterministic pattern check, and passive-voice detection is a heuristic that needs human review for exceptions.
- No field (CrUX/RUM) or lab (Lighthouse/DevTools) performance numbers were collected; the web-performance evidence is a static markup audit plus a browser load of the specimen.
- No live HTTP response was scanned with the header auditor; fixtures model typical weak and hardened responses. The tool is not a CSP evaluator or a penetration test.

## Кратко по-русски

Добавлены три двуязычных skill в разные домены: `communications/plain-language` (правила понятного языка и детерминированный линтер: длина предложения, пассив, номинализации, размытые слова, «should»), `frontend/web-performance` (бюджеты Core Web Vitals, статический аудит веса страницы, чек-лист полевых данных) и `security/security-headers` (базовые заголовки, HSTS, строгий CSP, флаги cookie, CORS и аудитор заголовков). Линтеры проверены на парных фикстурах «до/после» и покрыты 12 тестами; образец производительности открыт в Chromium 158 на 320 и 1280 px без ошибок и переполнения. Валидация: 132 skill, 0 ошибок и 0 предупреждений, у всех трёх — 100 % качества. Не проверялись: читательские исследования, полевые метрики производительности и сканирование живых HTTP-ответов.
