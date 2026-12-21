# Cinetic Studio and reference routing skills · 2026-12-21

Date: 2026-12-21. Scope: two new bilingual skills (`media/cinetic-studio`, `design/design-reference-stack`), their bundled files, tests and regenerated site artifacts.

## What was added

- **`media/cinetic-studio`** — library edition of Cinetic v3 Studio from [Leonxlnx/cinetic](https://github.com/Leonxlnx/cinetic/tree/main/skills/cinetic-studio) (MIT, commit `3f7836b6b7b49f09c4b9768d8930b1ca8004164b`). `SKILL.md` and `SKILL.ru.md` follow the library format; 23 upstream files (6 references, 12 Python scripts, 4 local HTML review pages, `LICENSE.txt`) are bundled verbatim under `examples/` and declared in `examples/manifest.txt` (24 of 32 allowed entries; largest file 66,951 bytes, limit 256 KiB per file). All 23 files match the upstream commit by git blob SHA-1 (23/23) and are pinned by SHA-256 in `tests/test_cinetic_studio_skill.py`. The scripts resolve `../references/catalog.json` and `../assets/*.html` relative to themselves, so the upstream sibling layout is preserved inside `examples/`.
- **`design/design-reference-stack`** — routing skill: eight reference galleries with "borrow / never copy / mandatory own addition" rules, task routes, verified external skill links (core five, wider set, hard gates, motion and process), a minimal 2026 stack, rules of use, a ledger template and an executable ledger checker.

## Evidence

| Check | Where it ran | Result |
| --- | --- | --- |
| Skill validation | `python -m claude_skills.cli validate --dir .claude/skills` | 123 skills, 0 errors, 0 warnings |
| Quality | `python -m claude_skills.cli quality --dir .claude/skills` | both new skills 100.0 on completeness, depth, code quality, freshness, bilingual; library average 97.9 % |
| Agent interop | `python scripts/check_agent_interop.py` | 123/123 skills portable |
| Python fences | `python scripts/check_python_fences.py` | 190 fences compiled (EN 95, RU 95) |
| Catalog, README, npm, docs | `catalog`, `sync_readme.py`, `sync_npm.py`, `build_docs.py` | 123 skills, 20 domains; README and npm snapshot in sync; 123 skill pages; site consistent |
| Upstream offline Studio check | upstream `evals/studio.py` on a reconstructed checkout (the 23 bundled files + upstream `SKILL.md` and `agents/openai.yaml`), Python 3.12, FFmpeg 9.1, skia-python 144.1, uharfbuzz 0.57.0 | exit 0 in 14.3 s: motion meter, coverage and transfers, lettering, sound catalog, kinetic type, encoded movie and frame player |
| Bundled tools from a portable export | `agent-skills export --name cinetic-studio` copy; `fx_preview.py --sheet ... --movie ...`, `tempo.py ... --tail 1`, `ffprobe` | 25 exported files; `FX.png` 2.36 MB; `FX.mp4` H.264, 640 × 360, 60/1 fps, 768 frames, 1.65 MB; `pace.json` 21.6 KB; 7.3 s |
| New pytest files (system Python) | `tests/test_cinetic_studio_skill.py`, `tests/test_design_reference_stack_examples.py` | 16 passed, 1 skipped (runtime smoke skipped: no skia-python / uharfbuzz in system Python) |
| Runtime smoke (isolated venv) | `tests/test_cinetic_studio_skill.py` in a temp venv with skia-python 144.1 and uharfbuzz 0.57.0 | 7 passed in 8.53 s |
| Full suite, baseline and after the change | `python -m pytest tests/ -q` | 10 failed, 714 passed, 109 skipped before; the same 10 environmental failures after, plus the new tests passing (see below) |

## What was not verified

- No launch film was produced or judged; music licensing, loudness targets and GPU rendering were not exercised beyond the upstream synthetic FX preview and upstream harness fixtures.
- Reference documents under `examples/references` stay in English; the Russian edition translates `SKILL.md` and the library edition text only.
- External skills named in `design-reference-stack` were not installed or run. Their README pages returned HTTP 200 on 2026-12-21; the ledger checker example was executed in pytest.
- Upstream `evals/studio.py` ran against the byte-identical bundled files with the upstream `SKILL.md`; it was not run against the library adaptation of `SKILL.md`, and it requires the optional Python packages and FFmpeg, so it is not part of the default CI gate.

## Pre-existing failures on origin/main (Windows without WSL)

- `tests/test_academy_pilot.py`: 3 failures — `UnicodeDecodeError: 'charmap' codec can't decode byte` while reading UTF-8 output with the Windows default code page.
- `tests/test_devops_contract_skill_examples.py`: 6 failures — `bash` is not available.
- `tests/test_wave2_mobile_desktop_slides_skill_examples.py::test_expo_rn_pure_logic_example`: 1 failure — WSL / `bash` is not installed.

All ten reproduce on an untouched `origin/main` worktree (`1c2c216`) before any change in this report.

## Generated artifacts and unrelated rebuild churn

- Regenerated: `skills_catalog.json`, `README.md`, `npm/skills_catalog.json`, `docs/skills_cinetic-studio.html`, `docs/skills/design-reference-stack.html`, domain pages (`design`, `media`), `docs/index.html`, `docs/search-index.json`, `docs/feed.xml`, `docs/sitemap.xml`, academy library index and review pages, adjacent skill pages' previous/next navigation.
- Reverted as unrelated to this change: six `docs/academy/*.zip` archives (identical entries, content and timestamps; only zip metadata is rewritten by the rebuild on Windows) and `docs/guides/Resume_Sergey_Sitnikov_DevOps_2026.html` (pre-existing builder drift between the committed page and the current generator). The site consistency check passes with those files restored.

## Кратко по-русски

Добавлены два двуязычных skill: `media/cinetic-studio` (адаптация Cinetic Studio v3, MIT, коммит `3f7836b6b7b4…`; 23 файла upstream лежат в `examples/` без изменений и попадают в `agent-skills export` через `examples/manifest.txt`) и `design/design-reference-stack` (правила по 8 галереям, маршруты «задача → стек», проверенные ссылки на внешние skills, жёсткие гейты и журнал заимствований). Валидация: 123 skill, 0 ошибок и 0 предупреждений, оба новых skill — 100 % качества. Офлайн-проверка upstream `evals/studio.py` прошла на вложенных файлах (14,3 с, код 0); из экспортированной копии получены `FX.png`, `FX.mp4` (H.264, 60 fps, 768 кадров) и `pace.json`. Не проверялись: реальный фильм, лицензии музыки, громкость, GPU-рендер и установка внешних skills. Десять падений полного `pytest` на `origin/main` в этой Windows-среде (нет `bash`/WSL и декодирование UTF-8 через charmap) существовали до изменений и не связаны с ними.
