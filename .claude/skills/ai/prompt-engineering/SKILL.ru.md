---
name: prompt-engineering
description: "Design effective prompts for LLMs: role framing, structured output, chain-of-thought, few-shot, and evaluation. Use to get reliable model behavior."
category: ai
tags: [prompt-engineering, ai, russian]
models: [sonnet, opus]
version: "1.0"
language: ru
original: prompt-engineering
author: ssrjkk
---
# Промпт-инжиниринг

> Формулируйте задачу и проверяйте результат независимо от промпта.

## Быстрый старт

Сохраните полный блок Python ниже как `demo.py` и запустите. Пример использует только синтетические данные.

```bash
python3 -I -S demo.py
```

## Когда использовать

- Используйте для извлечения типизированных данных или уточнения ответов модели.
- Для структурированных источников и точных бизнес-правил лучше детерминированный парсер.

## Практики

- Отделяйте доверенные инструкции от обрабатываемого текста. Структурированный вывод контролирует форму, не правдивость.
- Определите значения пропусков; запрашивайте краткие проверяемые основания или расчёт, где это нужно, а не скрытые рассуждения.
- Проверьте поддержку нужных частей схемы; различайте отказ и неполный ответ до разбора.

## Зависимости

Python 3.11+ и стандартная библиотека; пакеты, ключи и сеть не нужны.

## Примеры

```python
import json

instruction = (
    "Extract one person and their organization. Return JSON with keys "
    "name, organization, quote. Use null when no organization is stated. "
    "Copy a supporting quote exactly from the supplied text."
)
source = "Alice reviewed the draft."
user_content = json.dumps({"source_text": source})

def valid(raw: str, text: str) -> bool:
    try:
        obj = json.loads(raw)
    except (ValueError, RecursionError):
        return False
    if not isinstance(obj, dict) or set(obj) != {"name", "organization", "quote"}:
        return False
    return (
        isinstance(obj["name"], str) and bool(obj["name"].strip())
        and (obj["organization"] is None
             or isinstance(obj["organization"], str) and bool(obj["organization"].strip()))
        and isinstance(obj["quote"], str) and bool(obj["quote"].strip())
        and obj["quote"] in text
    )

assert json.loads(user_content)["source_text"] == source
assert valid('{"name":"Alice","organization":null,"quote":"Alice reviewed"}', source)
assert not valid('{"name":"Alice","organization":null,"quote":"made up"}', source)
assert not valid('{"name":"Alice","organization":null,"quote":""}', source)
assert not valid('{"name":"Alice","organization":false,"quote":"Alice"}', source)
assert not valid('["Alice"]', source)
print("prompt contract: PASS")
```

## Пошагово

1. Сначала опишите доверенную инструкцию и явный формат результата.
2. Начните с минимального промпта и отложенных примеров по каждому виду ошибок.
3. Проверяйте форму на границе приложения, а факты отдельно по исходному тексту.
4. Измеряйте успех задачи, неверный формат, отказы и неполные ответы на одном наборе до смены версии.

## Проверка

- Пример проверяет формат и дословную цитату; заранее заданный ответ ничего не доказывает о модели.
- Наличие точной цитаты не доказывает, что из неё следует имя или принадлежность к организации.

## Диагностика

- Если валидный JSON всё равно содержит выдуманные сущности, добавьте размеченные случаи с пропусками и смысловую проверку; строгий JSON-парсер этого не решит.

## Источники

- [OpenAI: Prompt engineering](https://developers.openai.com/api/docs/guides/prompt-engineering)
- [OpenAI: Structured outputs](https://developers.openai.com/api/docs/guides/structured-outputs)
