---
name: mlops
description: "Operate machine learning in production: experiment tracking, pipelines, model registry, serving, monitoring, and CI/CD for ML. Use for ML lifecycle."
category: ai
tags: [mlops, ai, russian]
models: [sonnet, opus]
version: "1.1.0"
language: ru
original: mlops
author: ssrjkk
---
# MLOps

Продвигайте проверенный артефакт модели, а не самый свежий запуск. Разделяйте оценку качества, записи реестра, выкатку и мониторинг сервиса.

## Быстрый старт

Для необязательного локального упражнения установите `mlflow-skinny==3.18.1`, `sqlalchemy` и `alembic`. Пример использует временную SQLite и синтетические метаданные, не запускает сервер и не загружает модель.

## Когда использовать

- Храните историю экспериментов и версии артефактов, если оцениваете или выкатываете модели повторно.
- Добавляйте полноценные пайплайны и автоматическое продвижение, когда их польза оправдывает сопровождение.
- Отделяйте полномочия для выкатки от обучения. Для выкладки фиксируйте проверяемую неизменяемую версию.

## Порядок работы

1. Зафиксируйте код, снимок данных и разбиение, рантайм и зависимости, seed, окружение и хеш артефакта. Одного seed мало.
2. Заранее определите критерии продвижения: схему и паритет предобработки, обязательные метрики и срезы, требования к сервису и одинаковые данные оценки.
3. Зарегистрируйте артефакт и сигнатуру. В MLflow используйте псевдоним (например, `champion`) или неизменяемую версию вместо устаревших стадий.
4. Отрепетируйте откат и настройку сервисов заранее. Переносите псевдоним только после проверок; испытайте точный артефакт на доле трафика и убедитесь, что сервис загрузил нужную версию.
5. Отдельно следите за качеством признаков, дрейфом, состоянием сервиса и задержкой появления меток. Дрейф сам по себе не доказывает потерю точности и не требует автоматического переобучения.

## Примеры

Сохраните первый блок как `gate.py`. Простые проверки иллюстрируют решение о выпуске; в реальности необходимы срезы по задачам и сервисные тесты.

```python
# gate.py
from math import isfinite


def approves(metric: float | None, schema_matches: bool) -> bool:
    return bool(schema_matches and metric is not None and isfinite(metric) and 0.85 <= metric <= 1.0)


assert approves(0.90, True)
assert not approves(None, True)
assert not approves(float("nan"), True)
assert not approves(float("inf"), True)
assert not approves(0.90, False)
```

Установив необязательные зависимости, сохраните второй блок как `registry_lab.py` и запустите `MLFLOW_DISABLE_TELEMETRY=true python registry_lab.py`. Поля `source` содержат локальные синтетические файлы, а не загружаемые модели. Операции API реестра действительно выполняются в SQLite.

```python
# registry_lab.py
from pathlib import Path
from tempfile import TemporaryDirectory

from mlflow import MlflowClient

from gate import approves

with TemporaryDirectory() as directory:
    root = Path(directory)
    uri = f"sqlite:///{root / 'registry.db'}"
    client = MlflowClient(tracking_uri=uri, registry_uri=uri)
    name = "sample"
    client.create_registered_model(name)
    first, second = root / "first.txt", root / "second.txt"
    first.write_text("synthetic artifact v1", encoding="utf-8")
    second.write_text("synthetic artifact v2", encoding="utf-8")
    old = client.create_model_version(name, source=first.as_uri())
    candidate = client.create_model_version(name, source=second.as_uri())

    client.set_registered_model_alias(name, "champion", old.version)
    assert not approves(0.79, True)
    assert client.get_model_version_by_alias(name, "champion").version == old.version
    if approves(0.90, True):
        client.set_registered_model_alias(name, "champion", candidate.version)
    assert client.get_model_version_by_alias(name, "champion").version == candidate.version

    client.set_registered_model_alias(name, "champion", old.version)
    assert client.get_model_version_by_alias(name, "champion").version == old.version
    assert client.get_model_version(name, candidate.version).source == second.as_uri()
```

## Проверка

- Пример отказа: нет обязательной метрики, число неконечное или не совпадает схема.
- Упражнение назначает `champion` одобренному кандидату и возвращает прежнюю версию. Обе версии по-прежнему доступны.
- Перед выпуском проверьте сигнатуру и предобработку на фиксированном кандидате. Затем проверьте на теневом трафике или выкатите на его долю. Сравните запросы и ошибки с контролем и убедитесь, что при откате загружена прежняя версия.

## Диагностика

- Обучение и сервис расходятся: сравните схему и предобработку на одинаковых эталонных примерах, включая порядок столбцов и пропуски.
- Псевдоним сменился, а трафик идёт на старую модель: проверьте обновление сервиса и версию, видимую в метриках.
- Есть сигнал дрейфа, но свежих меток нет: прежде чем менять модель, проверьте сбор и свежесть данных, а также изменения схемы.

## Источники

- [MLflow: работа с реестром](https://www.mlflow.org/docs/latest/ml/model-registry/workflow/)
- [MLflow: сигнатуры модели](https://mlflow.org/docs/latest/ml/model/signatures/)
