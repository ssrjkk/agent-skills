# Wave one: 18 bilingual skills, first publication batch

13 December 2026 UTC. We reviewed and revised both skill texts and ran their
exact examples on synthetic data, using the actual local runtime where
applicable. These regressions are scoped to the stated behaviors, not a
production certification or a benchmark.

| Skill | What was reproduced and what was not |
| --- | --- |
| [catalog-photo-mapper](../../.claude/skills/frontend/catalog-photo-mapper/SKILL.md) | Rejects corrupt or missing files, duplicate image bytes, non-square images and paths outside the catalog. No image identity or database writes tested. |
| [vibe-seo-audit](../../.claude/skills/frontend/vibe-seo-audit/SKILL.md) | Parser accepts reordered attributes and detects missing titles or main content, bad descriptions and invalid social metadata. No indexing or ranking claims. |
| [vibe-shop-normalizer](../../.claude/skills/frontend/vibe-shop-normalizer/SKILL.md) | Chromium confirmed stable card geometry with delayed SVG, keyboard activation and no horizontal overflow on three widths. No field CLS measurement. |
| [design-spec-md](../../.claude/skills/design/design-spec-md/SKILL.md) | Checks the localized example and rejects missing sections, acceptance IDs and duplicate IDs. Does not certify a real design process. |
| [design-taste-direction](../../.claude/skills/design/design-taste-direction/SKILL.md) | Chromium checks keyboard focus, copying, contrast and wrapping at two widths. Subjective taste and formal accessibility were not assessed. |
| [diagram-as-code](../../.claude/skills/design/diagram-as-code/SKILL.md) | Mermaid CLI renders both sources and emits SVG labels and accessible metadata. GitHub renderer parity was not tested. |
| [landing-page-pro](../../.claude/skills/design/landing-page-pro/SKILL.md) | Chromium checks keyboard skip link, CTA destination, FAQ and narrow viewport. No conversion or speed claims. |
| [ui-polish-audit](../../.claude/skills/design/ui-polish-audit/SKILL.md) | Chromium checks aligned desktop footers, stacked mobile cards, stable hover hit areas and forward and reverse Tab order. |
| [ui-ux-system-pro](../../.claude/skills/design/ui-ux-system-pro/SKILL.md) | Chromium checks selected light and dark contrast pairs, target size, keyboard activation and disabled focus exclusion. No WCAG certification. |
| [clean-architecture](../../.claude/skills/engineering/clean-architecture/SKILL.md) | Checks inward imports and domain validation before storing an order priced in integer cents. No production adapter tested. |
| [git-workflow](../../.claude/skills/engineering/git-workflow/SKILL.md) | Temporary repositories verify fast-forward and revert without rewriting ancestry. No remote or shared history changed. |
| [system-design](../../.claude/skills/engineering/system-design/SKILL.md) | Recomputes workload, payload storage, replica cost and error budget against fixed inputs. No real throughput or latency measured. |
| [embeddings](../../.claude/skills/ai/embeddings/SKILL.md) | Pure Python fixture checks cosine invariance and invalid vectors. Checks no embedding model or retrieval dataset quality. |
| [few-shot-learning](../../.claude/skills/ai/few-shot-learning/SKILL.md) | Verifies non-overlapping data groups and arithmetic on recorded outcomes. No model called or effectiveness benchmark claimed. |
| [function-calling](../../.claude/skills/ai/function-calling/SKILL.md) | Offline dispatcher exercises an allowlisted read-only function with bounded argument validation; no authenticated service calls. A mocked Responses SDK also verifies call IDs and structured errors. |
| [prompt-engineering](../../.claude/skills/ai/prompt-engineering/SKILL.md) | Checks deterministic structured-output parsing and quote matching against source text. No live model performance measured. |
| [context-engineering](../../.claude/skills/ai/context-engineering/SKILL.md) | Tests whole-record UTF-8 budgeting and explicit failure when mandatory records exceed the budget. This is not tokenizer conformance. |
| [rag-pipeline](../../.claude/skills/ai/rag-pipeline/SKILL.md) | Exercises filtering before ranking, citation and abstention on a fixed lexical corpus. No vector or language model quality claimed. |

## Reproduction

Python 3.12.16 / pytest 9.2.0, Git 2.56.1, Bash 5.2.37, Pillow 13.0.0,
Node 24.24.0, Playwright 1.66.0, Chromium 158.0.8127.0, and Mermaid CLI
12.2.0. The five files below extract rather than duplicate the bilingual
source. Browser and rendering tests that require optional external tooling
document their environment switches; default CI may skip those parts.

- `tests/test_catalog_quality_skill_examples.py`
- `tests/test_design_spec_taste_diagram_skill_examples.py`
- `tests/test_design_landing_polish_system_examples.py`
- `tests/test_engineering_skill_examples.py`
- `tests/test_wave1_ai_foundation_examples.py`
- `tests/test_model_refresh.py` (mocked Responses SDK adapter)

Reference links are in the skills: WHATWG, CSSWG and W3C for UI and
accessibility; Google Search Central for audited HTML expectations; Mermaid
and C4 for diagrams; Git, original Clean Architecture, and Google SRE for
engineering; and OpenAI developer documentation for hosted model concepts
that the offline demos deliberately do not test. Elasticsearch is not part
of this batch: its HTTPS client fixture passed earlier, but actual server
startup in the available runner has not been demonstrated.
