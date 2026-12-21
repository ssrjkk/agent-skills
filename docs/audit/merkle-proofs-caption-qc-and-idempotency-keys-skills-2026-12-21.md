# Merkle proofs, caption QC and idempotency-keys skills · 2026-12-21

Date: 2026-12-21. Scope: three new bilingual skills across three domains — `blockchain/merkle-proofs`, `media/caption-qc`, `backend/idempotency-keys` — each with a dependency-free Python script, fixtures and tests.

## What was added

| Skill | What it gives | Runnable example |
| --- | --- | --- |
| `blockchain/merkle-proofs` | Merkle tree builder and verifier: `0x00` leaf / `0x01` node domain separation, sorted-pair hashing, odd-node promotion, trusted-root guidance, OpenZeppelin / RFC 6962 conventions and cross-check notes | `merkle.py`: root `e766936e…8d63`, 3-hash proofs for the first four entries, 1-hash proof for the promoted fifth entry, `outsider: False` |
| `media/caption-qc` | SRT linter: cue numbering, timing syntax and ranges, overlaps, 1,000–7,000 ms duration, 42-character lines, two-line limit and 20 cps reading speed, with Netflix / BBC / WCAG defaults | `captions-lint.py captions-slow.srt`: 7 findings, exit 1; `captions-fixed.srt`: `Captions OK (5 cues)`, exit 0 |
| `backend/idempotency-keys` | Idempotency-Key store: request fingerprinting, fresh / replay / conflict outcomes, 409 in flight, 422 key reuse with a different body, handler-exception release and 24-hour TTL, aligned with the IETF draft and Stripe behaviour | `idempotency.py`: 8-line demo — one handler call across replay and conflict, 409 while in flight, fresh charge after TTL, two handler calls in total |

All three follow the library format: EN + RU editions with identical code blocks; all 21 primary-source URLs returned HTTP 200 on 2026-12-21.

## Evidence

| Check | Result |
| --- | --- |
| `validate --dir .claude/skills` | 150 skills, 0 errors, 0 warnings (info unchanged at 77) |
| `quality` | all three new skills 100.0 on every dimension; library average 98.3 %; nothing below 90 % |
| `check_agent_interop.py` | 150/150 skills portable |
| `check_python_fences.py` | 250 fences compiled (EN 125, RU 125) |
| New tests | `tests/test_blockchain_merkle_proofs_examples.py` (4 passed), `tests/test_media_caption_qc_examples.py` (3 passed), `tests/test_backend_idempotency_keys_examples.py` (4 passed) |
| Merkle proofs | documented 7-line output matched (root, proof sizes 3/3/3/3/1, `outsider: False`); empty list raises `ValueError`; single leaf gives an empty proof that verifies; outsider, tampered leaf, reversed proof, replaced sibling and different root all fail; internal node presented as a leaf fails (domain separation); sorted pairs are commutative; 3-leaf promotion root differs from duplicated-leaf padding; leaf hash differs from raw SHA-256 |
| Caption QC | draft prints the 7 documented lines and exits 1; fixed file prints `Captions OK (5 cues)` and exits 0; single cue prints `Captions OK (1 cue)`; empty file, BOM, CRLF, `00:00:99,000`, malformed block, dot timestamps, missing text, end before start, 8,500 ms duration, exact 20.0 cps boundary, 26.2 cps over limit and 43-character line covered |
| Idempotency keys | documented 8-line output matched; replay returns the stored response without calling the handler; different fingerprint returns 422 before running; in-flight duplicate returns 409 and different fingerprint wins over in-flight; failing handler releases the key so the retry runs fresh; exactly 24 h is still a replay and 24 h + 0.5 s executes fresh; custom TTL covered |
| Catalog, README, npm, docs | 150 skills, 20 domains, 20 roadmaps, 25 guides; README and npm snapshot in sync; site consistent; `docs/index.html` 279,324 bytes (budget 300,000) |
| Full suite and gates | 825 passed, 116 skipped, 0 failed; `ruff check src tests` passed; `mypy` only the 2 pre-existing Windows-only `killpg` errors; official skills-ref 150 EN + 150 RU; npm test 14/14 |

## What was not verified

- Merkle: the Solidity cross-check with OpenZeppelin `MerkleProof.verify`, keccak256 leaf encoding, gas costs and real on-chain deployment were not executed; the script covers SHA-256 trees only and `proof` has no bounds check.
- Caption QC: the linter reads text files only; playback sync, translation quality, speaker labels, CJK width counting and player rendering were not tested, and neither platform uploads nor a live WCAG audit were performed.
- Idempotency: the demo store is single-process and in memory; atomicity across concurrent workers, persistence, Redis/PostgreSQL semantics, crash-after-side-effect recovery and real HTTP middleware (400 on missing key, header handling) were not exercised.

## Кратко по-русски

Добавлены три двуязычных skill в разные домены: `blockchain/merkle-proofs` (построитель и проверяющий дерева Меркла: разделение доменов `0x00`/`0x01`, сортированные пары, продвижение нечётного узла, доверенный корень, конвенции OpenZeppelin и RFC 6962), `media/caption-qc` (линтер SRT: нумерация, таймкоды, перекрытия, длительность 1–7 с, строки до 42 символов, две строки, 20 cps; черновик даёт 7 находок, исправленный файл — `Captions OK (5 cues)`) и `backend/idempotency-keys` (хранилище ключей идемпотентности: отпечаток запроса, исходы fresh/replay/conflict, 409 in flight, 422 при другом теле, освобождение ключа при исключении, TTL 24 часа по черновику IETF и поведению Stripe). Валидация: 150 skill, 0 ошибок и 0 предупреждений, у всех трёх — 100 % качества, 11 новых тестов. Не проверялись: Solidity-сверка и газ для Меркла, воспроизведение и рендеринг в плеерах для субтитров, атомарность и персистентность хранилища ключей.
