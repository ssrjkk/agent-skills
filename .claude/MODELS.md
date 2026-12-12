# Models and compatibility / Модели и совместимость

Checked / Сверено: **2026-12-12**. The [versioned reference list](../models/provider-references.json) powers the live catalog. Links below are provider documentation, not independent benchmarks.

| Provider / Провайдер | Selected references / Избранные модели | Official source / Первоисточник |
| --- | --- | --- |
| OpenAI | GPT-6.3 Astra (`gpt-6.3-astra`); GPT-6.2 Sol (`gpt-6.2-sol`); GPT-6.2 Astra (`gpt-6.2-astra`) | [Models](https://developers.openai.com/api/docs/models), [Dec 11 changelog](https://developers.openai.com/api/docs/changelog) |
| Anthropic | Claude Sonnet 5.5 (`claude-sonnet-5-5`); Claude Opus 5.5 (`claude-opus-5-5`) | [Models overview](https://platform.claude.com/docs/en/models/overview) |
| Google | Gemini 4 Neon (`gemini-4-neon`) | [Gemini 4 Neon](https://aistudio.google.com/docs/models/gemini-4-neon) |
| Z.AI | GLM-5.4 (`glm-5.4`) | [Model lineup](https://docs.z.ai/guides/llm/glm-5.4) |

## English

- Prefer testing the exact provider model, endpoint and runtime capabilities used by your client. Access can differ by region, plan, or platform. An ID listed on a provider's site does not establish access for a particular account.
- Skill frontmatter retains historical compatibility hints for existing consumers. Skill pages may display the preserved aliases; they are not package defaults, allowlists, or proof that any specific model has passed evaluation. There is no complete model-by-skill test matrix.
- In the updated Python examples, set `OPENAI_MODEL` or `ANTHROPIC_MODEL` to override the documented default where applicable. Verify support for tools, structured output, and caching before swapping endpoints. GPT-6.2 tool-calling examples use the Responses API.
- Keep previous benchmark snapshots and measured model IDs unchanged. In the Margins fixture runs use synthetic data; they do not establish savings or quality on any live model.

## Русский

- Проверяйте точный идентификатор модели, API и возможности клиента. Доступ зависит от региона, платформы и тарифа. Запись в каталоге провайдера не гарантирует доступ конкретному аккаунту.
- Поля `models` в метаданных скиллов сохранены для обратной совместимости. На страницах могут отображаться прежние сокращения, а не список гарантированно протестированных моделей. Полной матрицы «скилл × модель» нет.
- В обновлённых Python-примерах модель можно переопределить через `OPENAI_MODEL` или `ANTHROPIC_MODEL`. Перед заменой API проверьте поддержку инструментов, структурированного вывода и кеша. Пример вызова инструментов GPT-6.2 использует Responses API.
- Старые замеры и идентификаторы моделей в результатах сохраняются. Синтетический прогон In the Margins не доказывает экономию или качество на реальной модели.
