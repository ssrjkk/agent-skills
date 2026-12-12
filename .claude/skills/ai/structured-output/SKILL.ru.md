---
name: structured-output
description: "Force LLMs to emit valid, schema-constrained structured output: JSON modes, function calling, JSON Schema validation, and error recovery. Use for reliable data extraction."
category: ai
tags: [structured-output, ai, russian]
models: [sonnet, opus]
version: "1.0"
language: ru
original: structured-output
updated: 2026-12-12
author: ssrjkk
---
# Structured Output (Структурированный вывод)

> Получение от LLM валидного, ограниченного схемой вывода.

## Быстрый старт
```bash
pip install openai pydantic jsonschema
# объединяйте response_format с JSON Schema для гарантированной формы
```

## Когда использовать
- Извлечение данных в типизированные записи
- Ответы API, которые должны соответствовать контракту
- Генерация аргументов tool/function
- Снижение нагрузки от битого вывода

## Лучшие практики

### Дизайн схемы
- Строгая JSON Schema под форму вывода
- `additionalProperties: false` — отбрасывать лишнее
- Держите схемы плоскими и примитивными, где можно
- Версионируйте схемы вместе с кодом

### Выбор режима
- Предпочитайте `response_format` провайдера (json_object / json_schema)
- Если вывод идёт в tool — function calling
- Без structured mode — few-shot + валидация
- Никогда не доверяйте невалидированному тексту

### Валидация и восстановление
- Валидируйте каждый ответ по схеме
- Возвращайте явную ошибку вместо выдуманных записей
- Ограничивайте повторы временных сбоев; не повторяйте отказы
- Записывайте категорию ошибки, а не исходный ответ

## Зависимости
```bash
pip install openai pydantic jsonschema
```

## Примеры
```python
import json
import os
import openai
from jsonschema import validate

client = openai.OpenAI()

SCHEMA = {
    "type": "object",
    "properties": {
        "name": {"type": "string"},
        "age": {"type": "integer", "minimum": 0},
        "emails": {"type": "array", "items": {"type": "string"}},
    },
    "required": ["name", "age", "emails"],
    "additionalProperties": False,
}

class ModelRefusal(RuntimeError):
    pass


class IncompleteResponse(RuntimeError):
    pass


def read_json_object(response) -> dict:
    if not response.choices:
        raise IncompleteResponse("No completion choices")
    choice = response.choices[0]
    if choice.message.refusal:
        raise ModelRefusal("The model refused the request")
    if choice.finish_reason != "stop" or not choice.message.content:
        raise IncompleteResponse(f"Unusable completion: {choice.finish_reason}")
    value = json.loads(choice.message.content)
    if not isinstance(value, dict):
        raise ValueError("Expected a JSON object")
    validate(instance=value, schema=SCHEMA)
    return value


def extract(text: str) -> dict:
    resp = client.chat.completions.create(
        model=os.getenv("OPENAI_MODEL", "gpt-6.2-sol"),
        messages=[{"role": "user", "content": f"Extract from: {text}"}],
        response_format={"type": "json_schema", "json_schema": {"name": "person", "strict": True, "schema": SCHEMA}},
    )
    return read_json_object(resp)
```
Отказ и фильтрация не являются ошибкой JSON. Не повторяйте их автоматически. При обрезанном ответе отдельно проверьте лимит вывода и не передавайте частичные данные дальше. Не подставляйте выдуманную запись вместо ошибки.
```python
# Извлечение через Pydantic
from pydantic import BaseModel, Field

class Person(BaseModel):
    name: str
    age: int = Field(ge=0)
    emails: list[str]

resp = client.chat.completions.parse(
    model=os.getenv("OPENAI_MODEL", "gpt-6.2-sol"),
    messages=[{"role": "user", "content": "The sample person is 30, email learner@example.test"}],
    response_format=Person,
)
choice = resp.choices[0]
if choice.message.refusal:
    raise ModelRefusal("The model refused the request")
parsed = choice.message.parsed
if choice.finish_reason != "stop" or parsed is None:
    raise ValueError("No structured response returned")
print(parsed.model_dump())
```
```python
# JSON mode фолбэк для провайдеров без json_schema
def extract_json_mode(text: str) -> dict:
    resp = client.chat.completions.create(
        model=os.getenv("OPENAI_MODEL", "gpt-6.2-sol"),
        messages=[
            {"role": "system", "content": "Respond only with valid JSON matching the schema."},
            {"role": "user", "content": text},
        ],
        response_format={"type": "json_object"},
    )
    return read_json_object(resp)
```

## Пошаговое руководство
1. Определите точную форму вывода как JSON Schema.
2. Выберите строжайший режим провайдера (schema > json_object > few-shot).
3. Реализуйте извлечение со схемой.
4. Проверьте, завершён ли ответ и нет ли отказа. Затем разберите JSON и проверьте схему.
5. Ограничьте повторы временных сбоев, а невалидные ответы отклоняйте.
6. Логируйте категории ошибок без содержимого запросов и ответов.
7. Добавьте тесты на реалистичные вводы, включая edge cases.
8. Версионируйте схемы и мониторьте дрейф.

## Валидация
1. Весь вывод парсится как валидный JSON
2. Каждый вывод удовлетворяет схеме (программная проверка)
3. Невалидный ввод даёт явную ошибку, а не выдуманную запись
4. Восстановление через retry работает без бесконечных циклов
5. Изменения контракта версионируются

## Устранение неполадок
- Вывод не проходит схему: ужесточите промпт, добавьте примеры или сузьте схему.
- Ошибки `additionalProperties`: есть лишние поля — поправьте схему.
- Модель игнорирует формат: переключитесь на function calling или guided generation.
