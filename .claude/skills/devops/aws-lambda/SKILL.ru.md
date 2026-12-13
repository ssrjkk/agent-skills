---
name: aws-lambda
description: "Builds and deploys serverless functions with AWS Lambda, API Gateway, and SAM/CDK. Use for event-driven architectures."
category: devops
tags: [aws-lambda, devops, russian]
models: [sonnet, opus]
version: "1.0"
language: ru
original: aws-lambda
---
# AWS Lambda

> Обрабатывайте пакеты стандартной очереди Amazon SQS без потери неуспешных сообщений.

## Быстрый старт

Сохраните полный блок Python ниже как `demo.py` и запустите. Пример использует только синтетические данные.

```bash
python3 -I -S demo.py
```

## Когда использовать

- Используйте для событийных задач в пределах лимитов Lambda; пример для стандартной SQS, не FIFO.
- До подключения существующей очереди проверьте параллелизм, visibility timeout и redrive.

## Практики

- Включите ReportBatchItemFailures в сопоставлении источника событий, иначе частичные ошибки не будут обработаны как задумано.
- Операция должна быть идемпотентной: доставки SQS повторяются. Вместо учебной операции используйте реальное действие с бизнес-ключом идемпотентности.
- Для FIFO остановитесь на первой ошибке и верните ID неуспешных и необработанных сообщений, чтобы сохранить порядок.

## Зависимости

Python 3.11+ и стандартная библиотека; пакеты, ключи и сеть не нужны.

## Примеры

```python
import json


def process_demo(body: str) -> None:
    obj = json.loads(body)
    if not isinstance(obj, dict) or obj.get("state") != "ready":
        raise ValueError("invalid demo job")


def lambda_handler(
    event: dict[str, list[dict[str, str]]], context: object,
) -> dict[str, list[dict[str, str]]]:
    failures: list[dict[str, str]] = []
    for record in event["Records"]:
        try:
            process_demo(record["body"])
        except ValueError:
            failures.append({"itemIdentifier": record["messageId"]})
    return {"batchItemFailures": failures}


if __name__ == "__main__":
    assert lambda_handler({"Records": [
        {"messageId": "a", "body": '{"state":"ready"}'},
        {"messageId": "b", "body": "not json"},
        {"messageId": "c", "body": '{"state":"ready"}'},
        {"messageId": "d", "body": '{"state":"blocked"}'},
    ]}, None) == {"batchItemFailures": [
        {"itemIdentifier": "b"}, {"itemIdentifier": "d"},
    ]}
    assert lambda_handler({"Records": []}, None) == {"batchItemFailures": []}
    print("standard SQS partial batch: PASS")
```

## Пошагово

1. Проверьте выбранный runtime в таблице поддержки AWS и закрепите зависимости для воспроизводимости.
2. На временной очереди проверьте mapping, права SQS и DLQ/redrive.
3. Задайте visibility timeout минимум в шесть раз больше таймаута функции плюс окно пакетирования, по рекомендациям AWS.
4. Проверьте частичный успех, повтор и таймаут; настройте алармы на возраст старейшего сообщения и DLQ.

## Проверка

- Локальный пример проверяет форму ответа, продолжение после ошибки в стандартной очереди и пустой пакет. AWS API не вызывается.
- Пример не проверяет долговременную идемпотентность, доставку очередью, доступность runtime или облачные интеграции.

## Диагностика

- Если успешные сообщения доставляются заново после частичной ошибки, проверьте флаг mapping и что обработчик не выбросил исключение за пределами обработки пакета.

## Нативное свойство event-source mapping

Добавьте свойство в Properties ресурса AWS::Lambda::EventSourceMapping для стандартной SQS; права и настройки очереди проверьте отдельно.

```yaml
FunctionResponseTypes:
  - ReportBatchItemFailures
```

## Источники

- [AWS: Lambda with Amazon SQS](https://docs.aws.amazon.com/lambda/latest/dg/with-sqs.html)
- [AWS: Handling SQS errors and partial batch responses](https://docs.aws.amazon.com/lambda/latest/dg/services-sqs-errorhandling.html)
- [AWS: Lambda runtimes](https://docs.aws.amazon.com/lambda/latest/dg/lambda-runtimes.html)
