---
name: airflow
description: 'Build Apache Airflow 3 DAGs with TaskFlow, explicit data intervals, and safe retries. Use for scheduled workflows and reproducible partition replays.'
category: data
tags: [airflow, data, russian]
models: [sonnet, opus]
version: 1.1
language: ru
original: airflow
author: ssrjkk
---
# Apache Airflow

> Соберите воспроизводимый DAG с интервалом данных через публичный API Airflow 3.

## Быстрый старт
Используйте Python 3.12 и Bash в новом каталоге с правом записи. Установите Airflow в отдельное окружение с официальным файлом ограничений. В примере не нужны веб-сервер и облако.

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install "apache-airflow==3.4.1"   --constraint "https://raw.githubusercontent.com/apache/airflow/constraints-3.4.1/constraints-3.12.txt"
export AIRFLOW_HOME="$PWD/airflow-home"
export AIRFLOW__CORE__DAGS_FOLDER="$PWD/dags"
export AIRFLOW__CORE__LOAD_EXAMPLES=False
export AIRFLOW_LAB_OUTPUT="$PWD/output"
mkdir -p "$AIRFLOW__CORE__DAGS_FOLDER"
airflow db migrate
```

## Когда использовать
- Запускать ETL по расписанию с входом и выходом для конкретной партиции или интервала.
- Связать задачи, которые можно повторять независимо и получать тот же результат при бэкфилле.
- Отслеживать ошибки и ответственность отдельных задач, а не всего монолитного процесса.
- Не используйте DAG как брокер событий с низкой задержкой и не передавайте большие данные через XCom.

## Лучшие практики

### Повторы и интервалы
- Определяйте имя результата по `data_interval_start`, а не по текущим часам.
- Явно задавайте расписание и `catchup`. Catchup управляет автоматическими прошлыми запусками; бэкфилл по запросу — отдельная операция.
- Для внешнего хранилища выберите идемпотентную запись или уникальный бизнес-ключ. Сделайте пересекающиеся запуски безопасными либо запретите их.
- Через XCom передавайте небольшие метаданные или ссылку, не содержимое партии.

### Ошибки и ответственность
- Не выполняйте сетевые запросы и тяжёлую инициализацию при импорте DAG.
- Выбирайте таймауты и повторы по известным временным сбоям; повтор постоянной ошибки тратит ресурсы.
- Проверьте отказ задачи и путь повтора на стенде. Не переносите выводы локального опыта на распределённое окружение.

## Зависимости
Пример рассчитан на Airflow 3.4.1 и Python 3.12. Нужен официальный constraints-файл для этой пары версий. В Windows используйте WSL: пример опирается на Bash и файловую систему POSIX.

```bash
airflow version
```

## Примеры
Сохраните блок как `dags/daily_orders.py` в подготовленном каталоге. Для каждого интервала он записывает один небольшой JSON. Временный файл находится на той же файловой системе, поэтому замена атомарна. Это приём локальной лаборатории, а не контракт общего хранилища для удалённых воркеров.

```python
import json
import os
from pathlib import Path
from tempfile import NamedTemporaryFile

import pendulum
from airflow.sdk import dag, get_current_context, task


@dag(start_date=pendulum.datetime(2026, 1, 1, tz="UTC"), schedule="@daily", catchup=False)
def daily_orders():
    @task
    def summarize() -> dict:
        start = get_current_context()["data_interval_start"]
        return {"interval": start.date().isoformat(), "count": 2, "total_cents": 275}

    @task
    def publish(summary: dict) -> None:
        destination = Path(os.environ["AIRFLOW_LAB_OUTPUT"])
        destination.mkdir(parents=True, exist_ok=True)
        target = destination / (summary["interval"] + ".json")
        with NamedTemporaryFile(mode="w", encoding="utf-8", dir=destination, delete=False) as temp:
            json.dump(summary, temp, sort_keys=True)
        Path(temp.name).replace(target)

    publish(summarize())


daily_orders()
```

Дважды запустите один интервал:

```bash
airflow dags list-import-errors
airflow dags test daily_orders 2026-02-01T00:00:00+00:00
airflow dags test daily_orders 2026-02-01T00:00:00+00:00
ls "$AIRFLOW_LAB_OUTPUT"
cat "$AIRFLOW_LAB_OUTPUT"/*.json
```

Ожидается ровно один файл для выбранного логического интервала: `count: 2` и `total_cents: 275`. При повторе его содержимое не меняется.

## Пошаговый процесс
1. Определите расписание, часовой пояс, идентификатор интервала и выход.
2. Опишите DAG на верхнем уровне через публичный SDK Airflow 3.
3. Свяжите задачи через TaskFlow; через XCom передавайте интервал или сводку.
4. Проверьте импорт и воспроизведите один интервал через `dags test`.
5. Убедитесь, что повтор заменяет тот же результат, а не добавляет второй.
6. Перед продакшеном проверьте конфигурацию воркеров и выберите общее долговечное хранилище.

## Валидация
- `airflow dags list-import-errors` не сообщает об ошибке импорта DAG.
- Оба запуска успешны и создают ровно один JSON: две строки и 275 копеек.
- Другому интервалу соответствует другое имя результата.
- В этом примере не запускаются веб-сервер и планировщик; параллельный бэкфилл, удалённое хранилище и оповещения продакшена не проверены.

## Решение проблем
- DAG не найден: проверьте `AIRFLOW_HOME`, `AIRFLOW__CORE__DAGS_FOLDER` и список ошибок импорта.
- Неверный интервал или дубль: перепроверьте часовой пояс, тип расписания и бизнес-ключ хранилища.
- SQLite и локальные файлы нужны для упражнения, не для многоворкерного продакшена.
- Источники: [быстрый старт Airflow](https://airflow.apache.org/docs/apache-airflow/stable/start.html), [публичный API Airflow 3](https://airflow.apache.org/docs/apache-airflow/stable/public-airflow-interface.html), [практики](https://airflow.apache.org/docs/apache-airflow/stable/best-practices.html).
