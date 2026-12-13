---
name: loki
description: "Проектируйте метки потоков Grafana Loki, поддерживаемый сбор и ограниченные запросы LogQL."
category: devops
tags: [loki, devops, russian]
models: [sonnet, opus]
version: "1.0"
language: ru
original: loki
author: ssrjkk
---
# Метки и запросы Grafana Loki

## Когда использовать

Спроектируйте потоки и запросы при реальной кардинальности. Для новых установок используйте Alloy или поддерживаемый сборщик: жизненный цикл Promtail завершился 2 марта 2026 года.

## Зависимости

```bash
python --version
```

## Быстрый старт

Сохраните как `demo.py` и запустите `python demo.py`. Тест только группирует синтетические записи по плану индексных меток.

```python
def index_labels(event: dict[str, str]) -> dict[str, str]:
    return {name: event[name] for name in ("service_name", "environment")}

events = [
    {"service_name": "reports", "environment": "demo", "request_id": "r1", "level": "error"},
    {"service_name": "reports", "environment": "demo", "request_id": "r2", "level": "info"},
]
streams = {tuple(sorted(index_labels(event).items())) for event in events}
assert len(streams) == 1
assert all("request_id" not in index_labels(event) for event in events)
print("Loki stream label plan OK")
```

## Примеры

```text
В индексе: предсказуемые метки сервиса и окружения.
В теле или согласованных структурированных метаданных: request id и другие поля, неподходящие для индекса.
```

```logql
{service_name="reports",environment="demo"} | json | __error__="" | level="error"
```

## Пошагово

1. Разрешите ограниченный набор меток с низкой кардинальностью. Считайте комбинации, а не только значения каждой метки; не индексируйте request id.
2. До сбора удаляйте лишние и чувствительные данные. Структурированные метаданные не заменяют хранилище секретов.
3. Ограничьте запрос потоком и интервалом времени. Используйте парсер и, если нужно, фильтр ошибок после парсинга.
4. Настройте хранение, компактор и лимиты по версии Loki; проверьте журналирование и ретенцию на тестовых данных.

## Проверка

Локальный план относит два request id к одному потоку и исключает их из меток. Loki, выполнение LogQL, хранение и производительность не проверяются.

## Устранение неполадок

Нет журналов: проверьте источник, tenant, время, метки и ошибки приёма. Много мелких потоков: найдите метки, меняющиеся на каждом экземпляре, запросе или пользователе.

## Первоисточники

- [Grafana Loki labels](https://grafana.com/docs/loki/latest/get-started/labels/)
- [LogQL log queries](https://grafana.com/docs/loki/latest/query/log_queries/)
- [Promtail migration to Alloy](https://grafana.com/docs/grafana-cloud/send-data/alloy/set-up/migrate/from-promtail/)
