---
name: observability-sre-highload
description: "Implements full-stack Observability (VictoriaMetrics, Loki, Vector, OpenTelemetry, Beyla eBPF, Pyroscope), SRE SLI/SLO/Error Budgets, and Highload Stateful clusters (CloudNativePG, Kafka KRaft Strimzi, ClickHouse Keeper). Use for resilient high-throughput production systems."
category: devops
tags: [observability, sre, prometheus, opentelemetry, pyroscope, postgresql, kafka, clickhouse]
models: [sonnet, opus, gpt-6, gemini-3, glm-5]
version: 1.0.0
created: 2026-10-28
updated: 2026-10-28
language: ru
original: observability-sre-highload
author: ssrjkk
---
# SRE-наблюдаемость под нагрузкой

> Сначала сделайте надёжные сигналы о состоянии сервиса, затем наращивайте инфраструктуру.

## Быстрый старт

Сохраните полный блок Python ниже как `demo.py` и запустите. Пример использует только синтетические данные.

```bash
python3 -I -S demo.py
```

## Когда использовать

- Используйте, если трафик или насыщение меняются, а средние по узлам скрывают влияние на пользователей.
- Отделяйте наблюдение от релизов, переключений и изменения ёмкости.

## Практики

- Используйте трафик, ошибки, задержку и насыщение с ограниченными метками и окнами.
- Сначала суммируйте запросы и ошибки, затем делите. Отсутствие трафика не доказывает отсутствие ошибок или успех.
- Выбирайте семплинг и хранение под задачу; не публикуйте ID пользователей, путей и произвольные запросы как метки.

## Зависимости

Python 3.11+ и стандартная библиотека; пакеты, ключи и сеть не нужны.

## Примеры

```python
from math import isclose

def ratio(shards: list[tuple[int, int]]) -> float | None:
    for bad, total in shards:
        if type(bad) is not int or type(total) is not int or not 0 <= bad <= total:
            raise ValueError("invalid event counts")
    all_events = sum(total for _, total in shards)
    return sum(bad for bad, _ in shards) / all_events if all_events else None

combined = ratio([(1, 1), (1, 999), (0, 0)])
assert combined is not None and isclose(combined, 0.002)
assert ratio([(0, 0)]) is None
assert ratio([(0, 100)]) == 0.0
try:
    ratio([(3, 2)])
except ValueError:
    pass
else:
    raise AssertionError("errors cannot exceed total")
print("weighted service signal: PASS")
```

## Пошагово

1. Определите пользовательский сигнал, владельца и ожидаемый трафик.
2. Проверьте агрегацию сервиса и шардов с разным трафиком и пустыми интервалами.
3. Показывайте объём рядом с долей ошибок, отсутствие телеметрии сигнализируйте отдельно.
4. Сверьте релизы и трассы до вывода о причине; запишите, чего не поймал мониторинг.

## Проверка

- Пример берёт синтетические счётчики по готовым окнам и проверяет взвешивание по трафику и отсутствие данных, а не PromQL или производительность.

## Диагностика

- Если малонагруженная зона определяет график, проверьте, не усреднены ли проценты вместо объединения счётчиков.

## Источники

- [Google SRE: Monitoring distributed systems](https://sre.google/sre-book/monitoring-distributed-systems/)
- [Prometheus: The rate function](https://prometheus.io/docs/prometheus/latest/querying/functions/#rate)
