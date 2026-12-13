---
name: few-shot-learning
description: "Designs and curates few-shot examples to guide LLM behavior, including example selection, formatting, and ordering. Use for task specification without fine-tuning."
category: ai
tags: [few-shot-learning, ai, russian]
models: [sonnet, opus]
version: "1.0"
language: ru
original: few-shot-learning
---
# Few-shot на примерах

> Показывайте задачу на примерах без изменения весов модели.

## Быстрый старт

Сохраните полный блок Python ниже как `demo.py` и запустите. Пример использует только синтетические данные.

```bash
python3 -I -S demo.py
```

## Когда использовать

- Разъясняйте на примерах границы классов и формат.
- Начните с zero-shot; используйте обычный код для однозначных правил.

## Практики

- Выбирайте примеры из обучающих групп, а не из отложенной проверки.
- Добавьте пограничные случаи и редкие метки; исключите дубли и неверную разметку.
- Фиксированный порядок упрощает сравнение. При динамическом выборе записывайте ID и не смешивайте данные разных клиентов.

## Зависимости

Python 3.11+ и стандартная библиотека; пакеты, ключи и сеть не нужны.

## Примеры

```python
import json

Example = tuple[str, str, str]
LABELS = {"billing", "technical", "unknown"}
DEMO: tuple[Example, ...] = (
    ("train-a", "I was charged twice", "billing"),
    ("train-b", "The page returns an error", "technical"),
    ("train-c", "Can you help?", "unknown"),
)
HOLDOUT: tuple[Example, ...] = (
    ("test-a", "My card charge is wrong", "billing"),
    ("test-b", "The app cannot open", "technical"),
    ("test-c", "I have a question", "unknown"),
)

def user_data(query: str, examples: tuple[Example, ...]) -> str:
    return json.dumps({
        "examples": [{"input": inp, "output": label} for _, inp, label in examples],
        "query": query,
    }, ensure_ascii=False)

def exact_count(outputs: tuple[str, ...], cases: tuple[Example, ...]) -> int:
    return sum(a in LABELS and a == label for a, (_, _, label)
               in zip(outputs, cases, strict=True))

instruction = "Classify query as billing, technical or unknown. Return the exact label."
assert not ({row[0] for row in DEMO} & {row[0] for row in HOLDOUT})
assert json.loads(user_data(HOLDOUT[0][1], ()))["examples"] == []
assert len(json.loads(user_data(HOLDOUT[0][1], DEMO))["examples"]) == 3
assert exact_count(("billing", "technical", "unknown"), HOLDOUT) == 3
assert exact_count(("billing", "Technical", ""), HOLDOUT) == 1
print("few-shot assembly and scoring: PASS")
```

## Пошагово

1. Определите допустимые метки и результат для неоднозначного случая.
2. Разделите данные по источнику, клиенту или документу до отбора примеров.
3. Сравните zero-shot и few-shot на одном отложенном наборе и неизменных модели и настройках.
4. Записывайте результаты по классам, затраты токенов и задержку; храните отдельный финальный набор.

## Проверка

- Пример проверяет сборку запроса, разделение групп и совпадения заранее записанных ответов, а не обучение или прирост.
- Не называйте маленькую регрессионную проверку бенчмарком. Неверный формат ответа засчитывается как промах, а не удаляется.

## Диагностика

- Если итоговый балл вырос, а редкий класс просел, проверьте разбивку по классам и выбранные примеры до релиза.

## Источники

- [OpenAI: Prompt engineering and few-shot learning](https://developers.openai.com/api/docs/guides/prompt-engineering)
