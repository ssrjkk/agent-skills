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
# Function Calling (Вызов функций)

> Подключение LLM к реальным функциям через tool calling.

## Быстрый старт
```bash
pip install openai
# объявите tools, дайте модели их вызвать, выполните и зациклите
```

## Когда использовать
- Запрос данных, вычислений или действий от модели
- Структурированное извлечение в определённые входы функций
- Agentic workflow с чередованием рассуждений и вызовов
- Снижение галлюцинаций через ограничение вывода схемами

## Лучшие практики

### Схемы инструментов
- Пишите ясные полные JSON-схемы на функцию
- Используйте `description` на каждом параметре
- Задавайте `required` и разумные `enum`/`pattern`
- Имена параметров должны говорить сами за себя

### Цикл вызова
- Читайте элементы `function_call` и отправляйте результаты как `function_call_output`.
- Поддерживайте несколько вызовов в одном ответе
- Передавайте исходный `call_id` в каждом результате.
- Ограничьте итерации во избежание runaway-циклов

### Валидация и восстановление
- Валидируйте аргументы до выполнения
- Возвращайте структурированные ошибки, которые читает модель
- Никогда не выполняйте опасные tools без апрува
- Логируйте полный трейс вызовов для отладки

### Промптинг
- Давайте модели контекст: когда вызывать каждый tool
- Просите использовать tools вместо угадывания ответов
- Примеры использования tools — в system prompt
- Описания tools должны соответствовать реальному поведению

## Зависимости
```bash
pip install openai pydantic
# опционально: instructor для schema-guided вызовов
```

## Примеры

Модель вызывает только учебный инструмент. Значения вымышлены; ни сеть, ни файловая система не затрагиваются. Установите OPENAI_MODEL при необходимости. previous_response_id использует сохранённое состояние провайдера.

```python
import json
import os
from openai import OpenAI

client = OpenAI()
model = os.getenv("OPENAI_MODEL", "gpt-6.2-sol")
tools = [{
    "type": "function",
    "name": "lookup_sample_weather",
    "description": "Look up fictional weather for a training example.",
    "strict": True,
    "parameters": {
        "type": "object",
        "properties": {"city": {"type": "string"}},
        "required": ["city"],
        "additionalProperties": False,
    },
}]

def dispatch(name, arguments):
    if name != "lookup_sample_weather":
        return {"error": "unknown tool"}
    try:
        data = json.loads(arguments)
    except (TypeError, ValueError):
        return {"error": "expected a JSON object"}
    if not isinstance(data, dict) or set(data) != {"city"} or not isinstance(data["city"], str):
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

## Пошаговое руководство
1. Напишите функции, которые модель должна вызывать.
2. Определите JSON-схемы с описаниями и required-полями.
3. Отправьте первый запрос с `tools` и намерением пользователя.
4. Выполните только разрешённые `function_call` и верните результаты с исходным `call_id`.
5. Циклите, пока модель не вернёт финальный текстовый ответ.
6. Валидируйте аргументы; возвращайте структурированные ошибки.
7. Добавьте guardrails для опасных действий.
8. Логируйте трейсы; тестируйте edge cases и битые аргументы.

## Валидация
1. Модель выдаёт валидные schema-conforming вызовы на тестовом наборе
2. Multi-call ответы выполняются по порядку
3. Ошибки возвращаются модели для восстановления
4. Цикл завершается в пределах лимита итераций
5. Опасные инструменты требуют явного апрува

## Устранение неполадок
- Модель не вызывает tools: добавьте примеры использования в system prompt.
- Невалидный JSON-args: ослабьте схемы или используйте guided generation.
- Циклы: ограничьте итерации и детектируйте повторяющиеся одинаковые вызовы.
