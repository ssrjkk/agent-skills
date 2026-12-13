---
name: function-calling
description: "Implement LLM function/tool calling: schemas, multi-call handling, validation, error recovery, and structured execution. Use for agent tool use."
category: ai
tags: [function-calling, ai, russian]
models: [sonnet, opus]
version: "1.0"
language: ru
original: function-calling
author: ssrjkk
---
# Вызов функций

> Запрос модели на вызов функции — данные. Решение об исполнении принимает приложение.

## Быстрый старт

Сохраните полный блок Python ниже как `demo.py` и запустите. Пример использует только синтетические данные.

```bash
python3 -I -S demo.py
```

## Когда использовать

- Используйте, если ассистенту нужен типизированный поиск или расчёт, которым владеет приложение.
- Если выбирать инструмент не нужно, проще текстовый ответ или прямой вызов обработчика.

## Практики

- Используйте явный список функций с узкими типами входа и выхода. Строгая схема провайдера улучшает формат, но не даёт прав.
- Применяйте права и ограничения на сервере перед вызовом. Не принимайте произвольные пути, код, URL или команды.
- Для операций записи вне этого примера отдельно учитывайте подтверждение и идемпотентность повторов.

## Зависимости

Python 3.11+ и стандартная библиотека; пакеты, ключи и сеть не нужны.

## Примеры

```python
import json

def dispatch(name: str, arguments: str) -> dict[str, str | int | bool]:
    if name != "sample_quote":
        return {"error": "unknown_tool"}
    if len(arguments) > 200:
        return {"error": "payload_too_large"}
    try:
        data = json.loads(arguments)
    except (ValueError, RecursionError):
        return {"error": "invalid_json"}
    if not isinstance(data, dict) or set(data) != {"quantity"}:
        return {"error": "invalid_arguments"}
    quantity = data["quantity"]
    if type(quantity) is not int or not 1 <= quantity <= 10:
        return {"error": "invalid_quantity"}
    return {"synthetic": True, "total_cents": 125 * quantity}

assert dispatch("sample_quote", '{"quantity":2}') == {
    "synthetic": True, "total_cents": 250,
}
assert dispatch("other", "{}") == {"error": "unknown_tool"}
assert dispatch("sample_quote", "{") == {"error": "invalid_json"}
assert dispatch("sample_quote", '{"quantity":true}') == {"error": "invalid_quantity"}
assert dispatch("sample_quote", '{"quantity":11}') == {"error": "invalid_quantity"}
assert dispatch("sample_quote", '{"quantity":2,"extra":0}') == {"error": "invalid_arguments"}
print("allowlisted local dispatch: PASS")
```

### Дополнительно: адаптер OpenAI Responses

Для этого дополнительного адаптера нужны OpenAI Python SDK, настроенный для SDK ключ и `OPENAI_MODEL` с доступной моделью, поддерживающей инструменты. Без подмены SDK пример делает сетевые запросы. Тест репозитория использует синтетический SDK, а не живую модель.

```python
import json
import os
from openai import OpenAI

client = OpenAI()
model = os.environ["OPENAI_MODEL"]
tools = [{
    "type": "function",
    "name": "lookup_sample_weather",
    "description": "Look up fictional weather for a training example.",
    "strict": True,
    "parameters": {
        "type": "object",
        "properties": {"city": {"type": "string", "enum": ["Tokyo"]}},
        "required": ["city"],
        "additionalProperties": False,
    },
}]

def dispatch(name, arguments):
    if name != "lookup_sample_weather":
        return {"error": "unknown tool"}
    if not isinstance(arguments, str) or len(arguments) > 200:
        return {"error": "invalid payload"}
    try:
        data = json.loads(arguments)
    except (ValueError, RecursionError):
        return {"error": "expected a JSON object"}
    if not isinstance(data, dict) or set(data) != {"city"} or data["city"] != "Tokyo":
        return {"error": "expected a city name"}
    return {"city": data["city"], "sample_temp_c": 18, "synthetic": True}

response = client.responses.create(
    model=model, input="Use the demo tool for Tokyo and label the result synthetic.", tools=tools,
)
for round_number in range(4):
    calls = [item for item in response.output if item.type == "function_call"]
    if not calls:
        print(response.output_text)
        break
    if len(calls) > 8 or len({call.call_id for call in calls}) != len(calls):
        raise RuntimeError("Invalid number or duplicate call IDs")
    if round_number == 3:
        raise RuntimeError("Tool-call limit reached")
    results = [{
        "type": "function_call_output",
        "call_id": call.call_id,
        "output": json.dumps(dispatch(call.name, call.arguments)),
    } for call in calls]
    response = client.responses.create(
        model=model, previous_response_id=response.id, input=results, tools=tools,
    )
```

## Пошагово

1. Задайте схему с обязательными полями и закрытыми объектами. Зарегистрируйте только нужные имена.
2. При адаптации к API сверьте текущий формат событий провайдера и связывайте результат с исходным ID вызова.
3. Проверяйте имя, форму и диапазон данных; возвращайте ограниченные структурированные ошибки.
4. Ограничьте число раундов и суммарных вызовов; различайте ответ, отказ и незавершённый результат.

## Проверка

- Пример проверяет локальный учебный расчёт, неверный JSON, неизвестное имя и недопустимые аргументы. Модель не вызывается.
- Интеграционными тестами отдельно покройте несколько запросов, повторные ID, таймаут, частичные ошибки и исчерпание лимита.

## Диагностика

- Если результаты не связываются с вызовом, проверьте исходный ID вызова и привязку результата; ID ответа и имя инструмента его не заменяют.

## Источники

- [OpenAI: Function calling and strict mode](https://developers.openai.com/api/docs/guides/function-calling)
