---
name: observability-llm
description: "LLM observability with Langfuse/LangSmith"
category: devops
tags: [observability-llm, devops, russian]
models: [sonnet, opus]
version: "1.0"
language: ru
original: observability-llm
---
# Наблюдаемость LLM

> Собирайте полезные сигналы без экспорта промптов и выдуманных метрик.

## Быстрый старт

Сохраните полный блок Python ниже как `demo.py` и запустите. Пример использует только синтетические данные.

```bash
python3 -I -S demo.py
```

## Когда использовать

- Используйте для путей инференса и поиска, где измеримы задержка, ошибки и расход токенов.
- Качественную оценку ответа ведите отдельно от эксплуатационной телеметрии.

## Практики

- Используйте список разрешённых атрибутов; не записывайте промпты, ответы, ключи и метки пользователей по умолчанию.
- Пишите измеренные провайдером токены; пропускайте неизвестные значения вместо нуля.
- Закрепляйте ревизию конвенций и SDK; поля учебного примера локальные и не являются протоколом OpenTelemetry.

## Зависимости

Python 3.11+ и стандартная библиотека; пакеты, ключи и сеть не нужны.

## Примеры

```python
from math import isfinite

def observation(result: dict[str, object], seconds: float) -> dict[str, str | int | float]:
    if not isfinite(seconds) or seconds < 0:
        raise ValueError("invalid elapsed time")
    status = result.get("status")
    if status not in ("ok", "error", "timeout"):
        raise ValueError("invalid status")
    exported: dict[str, str | int | float] = {
        "status": str(status), "elapsed_seconds": seconds,
    }
    for key in ("input_tokens", "output_tokens"):
        value = result.get(key)
        if value is None:
            continue
        if type(value) is not int or value < 0:
            raise ValueError("invalid usage")
        exported[key] = value
    return exported

assert observation({"status": "ok", "prompt": "not exported", "input_tokens": 0}, 0.2) == {
    "status": "ok", "elapsed_seconds": 0.2, "input_tokens": 0,
}
assert "input_tokens" not in observation({"status": "error"}, 0.1)
try:
    observation({"status": "ok", "output_tokens": True}, 0.1)
except ValueError:
    pass
else:
    raise AssertionError("boolean was accepted as token usage")
print("minimal telemetry contract: PASS")
```

## Пошагово

1. Задайте единицы и покрытие сигналов: секунды, счётчики, долю запросов с данными о токенах.
2. Публикуйте только ограниченные категории операций, моделей и статусов; корреляционные ID держите в защищённых трассах, где нужны.
3. До реального экспорта проверьте синтетические записи и настройте хранение и редактирование в сборщике и экспортёре.
4. До выпуска сравните нагрузочные прогоны с телеметрией и без неё.

## Проверка

- Локальный тест проверяет исключение учебного содержимого, отсутствие неизвестных данных, сохранение нуля и ошибку на неверных значениях.
- Он не тестирует коллектор и не оценивает стоимость по токенам.

## Диагностика

- Если токены внезапно упали до нуля, проверьте ошибки провайдера и покрытие usage, прежде чем объяснять это трафиком.

## Источники

- [OpenTelemetry: Gen AI semantic conventions repository](https://github.com/open-telemetry/semantic-conventions-genai)
- [OpenTelemetry: Handling sensitive data](https://opentelemetry.io/docs/security/handling-sensitive-data/)
