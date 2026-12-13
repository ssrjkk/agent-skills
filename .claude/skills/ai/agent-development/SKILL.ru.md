---
name: agent-development
description: "Build bounded agents with explicit tool validation, stopping rules and repeatable offline evaluations."
category: ai
tags: [agent-development, ai, russian]
models: [sonnet, opus]
version: "1.0"
language: ru
original: agent-development
author: ssrjkk
---
# Agent Development

## Когда использовать

Цикл с инструментами нужен, если следующий шаг зависит от результата. Для заранее известной последовательности предпочтите обычный код. В учебном примере используются предсказуемый планировщик и две синтетические заметки, а не языковая модель и не реальный поиск.

## Быстрый старт

Демонстрация запускается без ключей и обращения к внешним сервисам.

```bash
python agent_demo.py
```

## Примеры

<!-- bounded-ai-smoke -->
```python
from collections.abc import Callable
from dataclasses import dataclass

NOTES = {"hours": "The demo opens at 09:00.", "room": "The demo meets in room B."}


@dataclass(frozen=True)
class Call:
    tool: str
    key: str


def run(decide: Callable[[tuple[str, ...]], Call | None], limit: int = 3):
    if limit < 1:
        raise ValueError("limit must be positive")
    observations: list[str] = []
    seen: set[Call] = set()
    for _ in range(limit):
        call = decide(tuple(observations))
        if call is None:
            return "finished", observations
        if call.tool != "read_note" or call.key not in NOTES:
            return "invalid-tool-or-key", observations
        if call in seen:
            return "repeated-call", observations
        seen.add(call)
        observations.append(NOTES[call.key])
    return "budget-exhausted", observations


def fixture(history: tuple[str, ...]) -> Call | None:
    if not history:
        return Call("read_note", "hours")
    return None


if __name__ == "__main__":
    status, notes = run(fixture)
    print(status, *notes, sep="\n")
```

## Пошаговая настройка

1. Запишите цель, допустимые данные и действия, условия остановки. Приложение проверяет список разрешённых операций: планировщик не может вызвать произвольную функцию.
2. Считайте ответы инструментов недоверенными данными. Проверяйте формат вызова провайдера и аргументы, сохраняйте связь вызова с ответом, не превращайте текст из источника в инструкции.
3. Введите лимиты шагов и вызовов, сроки и безопасный журнал. Если действие меняет внешний мир, привяжите явное согласие к конкретному действию и не повторяйте его вслепую.

## Валидация

Сохраните код как `agent_demo.py` и запустите на Python 3.11+. При успехе он печатает `finished` и время открытия. Подставной планировщик позволяет проверять неверные действия, повторные вызовы и исчерпание лимита без ключей и сети.

## Ограничения

Пример не проверяет качество решений модели, сохранение состояния, тайм-ауты и согласование действий. Для них нужны отдельные позитивные, негативные и аварийные сценарии. Храните только нужный контекст и удаляйте чувствительные значения из журналов. Здесь повторы запрещены правилами примера; в другом процессе повторное чтение изменяемых данных может быть оправдано.

## Источники

- [OpenAI tool calling](https://platform.openai.com/docs/guides/function-calling)
- [Anthropic: Building effective agents](https://www.anthropic.com/research/building-effective-agents)
