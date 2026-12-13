---
name: context-engineering
description: "Curate LLM context windows for quality and cost: system prompts, compaction, just-in-time retrieval, progressive disclosure, and token budgets. Use for effective agent context."
category: ai
tags: [context-engineering, ai, russian]
models: [sonnet, opus]
version: "1.0"
language: ru
original: context-engineering
author: ssrjkk
---
# Контекст-инжиниринг

> Ограничивайте размер контекста, не превращая сводки и найденные данные в доверенные инструкции.

## Быстрый старт

Сохраните полный блок Python ниже как `demo.py` и запустите. Пример использует только синтетические данные.

```bash
python3 -I -S demo.py
```

## Когда использовать

- Применяйте для длинных диалогов, поиска и задач с инструментами.
- Храните отдельно неизменяемые правила, текущую задачу, последние сообщения и вспомогательные данные.

## Практики

- Резервируйте место под ответ до расчёта входа. Учитывайте токенизацию модели и служебные расходы формата и инструментов; символы не равны токенам.
- Не повышайте сводки и выдачу поиска до роли system/developer. Храните источник и срок актуальности памяти.
- Убирайте дубли и материал с низким приоритетом; сохраняйте целые сообщения и пары вызов-результат.

## Зависимости

Python 3.11+ и стандартная библиотека; пакеты, ключи и сеть не нужны.

## Примеры

```python
def cost(text: str) -> int:
    return len(text.encode("utf-8"))

def pack(rules: str, task: str, ranked: list[str], cap: int, reserve: int) -> dict[str, object]:
    if not 0 <= reserve <= cap:
        raise ValueError("invalid reserve")
    left = cap - reserve - cost(rules) - cost(task)
    if left < 0:
        raise ValueError("mandatory messages exceed budget")
    admitted: list[str] = []
    for item in dict.fromkeys(ranked):
        if item and cost(item) <= left:
            admitted.append(item)
            left -= cost(item)
    # Logical channels only; this structure is not a provider's message format.
    return {"trusted_instruction": rules, "task": task, "reference_data": admitted}

got = pack("Policy", "Task", ["é", "é", "long item", "ok"], 16, 2)
assert got == {
    "trusted_instruction": "Policy",
    "task": "Task",
    "reference_data": ["é", "ok"],
}
try:
    pack("Policy", "Task", ["ok"], 10, 1)
except ValueError:
    pass
else:
    raise AssertionError("mandatory overflow was ignored")
print("context packing: PASS")
```

## Пошагово

1. Задайте лимит и резерв для вывода, формата и инструментов.
2. Сначала добавьте обязательные сообщения. Явно сообщите об ошибке, если они не влезают.
3. Отберите только релевантные вспомогательные записи целиком; держите их в роли с меньшим доверием или отдельном поле данных.
4. Проверяйте итоговый сериализованный запрос с учётом провайдера и наблюдайте фактический расход.

## Проверка

- Пример считает байты UTF-8 как условные единицы и сохраняет резерв; это не токены и не гарантия попадания в лимит API.
- Он проверяет сохранение инструкции, добавление целыми записями, удаление дублей и переполнение обязательных сообщений.

## Диагностика

- Если сводка изменила выбор или разрешения пользователя, восстановите их из первичного источника, а не из сгенерированного текста.

## Источники

- [OpenAI: Conversation state and context windows](https://developers.openai.com/api/docs/guides/conversation-state)
