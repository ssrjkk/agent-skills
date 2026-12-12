---
name: prompt-caching
description: "Optimize LLM cost and latency with prompt caching: cacheable prefixes, provider-specific settings, context layout, and cache-aware prompting. Use for high-volume apps."
category: ai
tags: [prompt-caching, ai, russian]
models: [sonnet, opus]
version: "1.0"
language: ru
original: prompt-caching
updated: 2026-12-12
author: ssrjkk
---
# Prompt Caching (Кэширование промптов)

> Снижение стоимости и задержки LLM через кэширование повторяющихся префиксов промптов.

## Быстрый старт
```python
import os
from pathlib import Path
from openai import OpenAI

client = OpenAI()
model = os.getenv("OPENAI_MODEL", "gpt-6.2-sol")
# Use a sufficiently long, non-sensitive reference shared by the requests.
stable_prefix = Path("stable-prefix.txt").read_text(encoding="utf-8")
question = "Summarize the support policy for returns."
resp = client.responses.create(
    model=model,
    input=[
        {"role": "developer", "content": [{
            "type": "input_text", "text": stable_prefix,
            "prompt_cache_breakpoint": {"mode": "explicit"},
        }]},
        {"role": "user", "content": question},
    ],
    prompt_cache_key="support-workflow-v1",
    prompt_cache_options={"mode": "explicit", "ttl": "30m"},
)
details = getattr(resp.usage, "input_tokens_details", None)
print("cache reads:", getattr(details, "cached_tokens", None))
print("cache writes:", getattr(details, "cache_write_tokens", None))
```

Явная граница оставляет текущий вопрос вне записи в кеш для этого запроса. Это не гарантия отсутствия хранения у провайдера. Сравнивайте холодные и повторные вызовы при одинаковых настройках: отдельно учитывайте обычный ввод, чтение, запись по TTL и вывод. Если поле или тариф неизвестны, экономию не заявляйте.

## Когда использовать
- Чат с длинными system-промптами или определениями tools
- Агенты с большим контекстом, повторяющимся между ходами
- RAG-приложения со стабильными системными инструкциями
- Высоконагруженные эндпоинты, где важна стоимость

## Лучшие практики

### Раскладка
- Стабильный контент первым: system prompt, tools, статичный контекст
- Динамический контент последним: пользовательские ходы, retrieved chunks
- Держите стабильный префикс во всех запросах
- Минимальный кэшируемый размер зависит от провайдера (например, 1024+ токенов)

### Cache-Control
- Используйте параметры кеширования конкретного API и модели
- TTL под ваш паттерн доступа
- Не кэшируйте секреты или per-user данные
- Проверяйте cache hits через usage metadata (`cached_tokens`)

### Дизайн под кэш
- Держите system prompt идентичным между вызовами
- Отделяйте статичные определения tools от динамического ввода
- Переиспользуйте один префикс для всего диалога
- Эфемерные данные — в конце контекста

### Измерение
- Отслеживайте cached vs uncached токены в usage
- Меряйте снижение задержки на запрос
- Мониторьте cache hit rate со временем
- Сравнивайте стоимость до и после оптимизации

## Зависимости
```bash
pip install openai anthropic
```

## Примеры

В OpenAI передавайте параметры кеша в теле запроса Responses. Не заменяйте их HTTP-заголовком Cache-Control. Для Anthropic маркер кеша задаётся на блоке. Проверяйте лимиты и цену записи у провайдера.

```python
import os
from anthropic import Anthropic

client = Anthropic()

def ask(question: str, stable_prompt: str) -> str:
    resp = client.messages.create(
        model=os.getenv("ANTHROPIC_MODEL", "claude-sonnet-5-5"),
        max_tokens=1024,
        system=[{"type": "text", "text": stable_prompt, "cache_control": {"type": "ephemeral"}}],
        messages=[{"role": "user", "content": question}],
    )
    print("cache read:", resp.usage.cache_read_input_tokens)
    print("cache written:", resp.usage.cache_creation_input_tokens)
    return "".join(block.text for block in resp.content if block.type == "text")
```

```python
def summarize_openai_cache(usage) -> dict:
    details = getattr(usage, "input_tokens_details", None)
    read = getattr(details, "cached_tokens", None)
    written = getattr(details, "cache_write_tokens", None)
    total = getattr(usage, "input_tokens", None)
    return {
        "input_tokens": total,
        "cache_read_tokens": read,
        "cache_write_tokens": written,
        "hit_fraction": read / total if read is not None and total else None,
    }
```

## Пошаговое руководство
1. Найдите стабильный префикс в промптах (system, tools, статика).
2. Переместите динамический контент в конец контекста.
3. Пометьте префикс cacheable механизмом провайдера.
4. Проверяйте cache hits в usage metadata.
5. Меряйте задержку и стоимость до/после.
6. Настройте TTL и минимальные токены под ваш трафик.
7. Не кэшируйте per-user или секретные данные.
8. Мониторьте hit rate и держите префикс байт-в-байт идентичным.

## Валидация
1. Usage показывает cached токены на повторных запросах
2. Задержка падает для кэшируемой части
3. Стоимость на запрос заметно снижается
4. Ответы остаются корректными после cache hits
5. Секретов нет в кэшируемом префиксе

## Устранение неполадок
- Нет cache hits: префикс различается между вызовами — держите его байт-в-байт идентичным.
- Короткие промпты: поднимите префикс выше минимума провайдера.
- Инвалидация кэша: изменение префикса инвалидирует — проектируйте под стабильность.
