---
name: prometheus-grafana
description: "Set up monitoring with Prometheus and Grafana: metrics, exporters, alerting rules, dashboards, and SLO tracking. Use for observability."
category: devops
tags: [prometheus-grafana, devops, russian]
models: [sonnet, opus]
version: "1.0"
language: ru
original: prometheus-grafana
author: ssrjkk
---
# Prometheus и Grafana

> Проверяйте семантику алертов до использования в графиках и пейджинге.

## Быстрый старт

Сохраните полный блок Python ниже как `demo.py` и запустите. Пример использует только синтетические данные.

```bash
python3 -I -S demo.py
```

## Когда использовать

- Используйте Prometheus для метрик с ограниченным числом рядов, Grafana для анализа и графиков.
- Назначьте одного владельца маршрутизации на алерт и не дублируйте его в разных rulers.

## Практики

- Для счётчиков применяйте rate до агрегации, чтобы учитывать сбросы отдельных инстансов.
- Различайте пропажу рядов, нулевой знаменатель и ноль ошибок. Отдельно тестируйте выражение и поведение No Data.
- Не выставляйте стандартные данные входа Grafana наружу и не подавайте неприкреплённые demo-образы как production.

## Зависимости

Python 3.11+ и стандартная библиотека; пакеты, ключи и сеть не нужны.

## Примеры

```python
from math import isfinite

def threshold(samples: list[float | None], bound: float, periods: int) -> list[str]:
    if periods < 1 or not isfinite(bound):
        raise ValueError("invalid threshold configuration")
    streak = 0
    states = []
    for sample in samples:
        if sample is None or not isfinite(sample):
            streak = 0
            states.append("no_data")
        elif sample > bound:
            streak += 1
            states.append("firing" if streak >= periods else "pending")
        else:
            streak = 0
            states.append("normal")
    return states

assert threshold([1.0, 1.01, 1.02, None, 2.0, 3.0, 0.0], 1.0, 2) == [
    "normal", "pending", "firing", "no_data", "pending", "firing", "normal",
]
assert threshold([float("nan")], 1.0, 1) == ["no_data"]
print("alert threshold and no-data fixture: PASS")
```

## Пошагово

1. Вынесите повторяемые запросы в recording rules и согласуйте наборы меток по обе стороны деления.
2. Запустите promtool check rules и promtool test rules версией, соответствующей установленному Prometheus.
3. Проверьте порог, длительность, восстановление и отсутствие targets.
4. Явно настройте No Data/Error в Grafana и отдельно проверьте отправку уведомлений.

## Проверка

- Учебный порог использует последовательные наблюдения, не времена вычисления Prometheus или переходы состояний Grafana; для них используйте нативные тесты.

## Диагностика

- Если дашборд показывает ноль, а алерт сообщает No Data, проверьте преобразование null, сбор метрик и совпадение меток.

## Нативный alerts.yml

Простой алерт глубины очереди. Для пропавших рядов нужна отдельная проверка по перечню ожидаемых targets.

```yaml
groups:
  - name: demo
    rules:
      - alert: QueueDeep
        expr: demo_queue_depth > 10
        for: 2m
```

## Нативный alerts.test.yml

Сохраните рядом с alerts.yml. Запустите promtool check rules alerts.yml и promtool test rules alerts.test.yml.

```yaml
rule_files: [alerts.yml]
evaluation_interval: 1m
tests:
  - interval: 1m
    input_series:
      - series: 'demo_queue_depth{job="demo"}'
        values: '10 11 12 13 9'
    alert_rule_test:
      - eval_time: 2m
        alertname: QueueDeep
        exp_alerts: []
      - eval_time: 3m
        alertname: QueueDeep
        exp_alerts:
          - exp_labels:
              job: demo
      - eval_time: 4m
        alertname: QueueDeep
        exp_alerts: []
```

## Источники

- [Prometheus: Unit testing rules](https://prometheus.io/docs/prometheus/latest/configuration/unit_testing_rules/)
- [Grafana: No Data and Error states](https://grafana.com/docs/grafana/latest/alerting/fundamentals/alert-rule-evaluation/nodata-and-error-states/)
