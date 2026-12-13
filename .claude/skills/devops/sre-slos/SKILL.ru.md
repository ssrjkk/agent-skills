---
name: sre-slos
description: "Define reliability with SRE practices: SLIs, SLOs, error budgets, and data-driven deploy decisions. Use for balancing features with reliability."
category: devops
tags: [sre-slos, devops, russian]
models: [sonnet, opus]
version: "1.0"
language: ru
original: sre-slos
---
# Цели уровня сервиса (SLO)

> Определяйте бюджет ошибок и алерты на скорость его расходования в нужных окнах.

## Быстрый старт

Сохраните полный блок Python ниже как `demo.py` и запустите. Пример использует только синтетические данные.

```bash
python3 -I -S demo.py
```

## Когда использовать

- Используйте для пользовательского сценария с явными хорошими и всеми событиями.
- Исключайте только согласованные события; отсутствие телеметрии проверяйте отдельно.

## Практики

- В формулах цель пишите дробью: 99,9% — это 0,999. Burn rate делит наблюдаемую долю ошибок на допустимую.
- Определение событий одинаково для короткого и длинного окон. Пейдж для одного уровня требует превышения в обоих.
- Выбирайте пороги по допустимому расходу бюджета и длительности окон, а не по случайным процентам из примера.

## Зависимости

Python 3.11+ и стандартная библиотека; пакеты, ключи и сеть не нужны.

## Примеры

```python
from math import isclose

def burn(bad: int, total: int, target: float) -> float | None:
    if not 0 < target < 1 or not 0 <= bad <= total:
        raise ValueError("invalid target or counts")
    return bad / total / (1 - target) if total else None

def should_page(short: float | None, long: float | None, limit: float) -> bool:
    return short is not None and long is not None and short > limit and long > limit

rate = burn(20, 1_000, 0.999)
assert rate is not None and isclose(rate, 20)
assert should_page(rate, burn(200, 10_000, 0.999), 14.4)
assert not should_page(rate, burn(5, 10_000, 0.999), 14.4)
assert not should_page(burn(0, 0, 0.999), rate, 14.4)
assert isclose(0.02 * 30 * 24 / 1, 14.4)
print(" multiwindow error-budget burn: PASS".strip())
```

## Пошагово

1. Выберите период и зафиксируйте допустимые события, источник, владельца.
2. Задайте уровни и пары окон. Например, 2% бюджета за час из 30 дней соответствуют burn rate 14,4 при стабильном трафике.
3. Отдельно проверьте пороги и малый/нулевой трафик. При малом объёме используйте синтетические проверки.
4. Сверьте интервалы, алерты и реакцию с владельцами; запишите ограничения.

## Проверка

- Пример работает с синтетическими счётчиками, не изображает Kubernetes SLO API, живой алерт или прогноз числа уведомлений.

## Диагностика

- Если пейджи постоянно приходят при редких запросах, изучите знаменатели и рассмотрите порог минимального трафика с отдельной проверкой отсутствия данных.

## Источники

- [Google SRE Workbook: Alerting on SLOs](https://sre.google/workbook/alerting-on-slos/)
