---
name: kafka
description: "Проверяйте порядок в партициях Kafka, доставку producer, offsets consumer и гарантии хранения."
category: devops
tags: [kafka, devops, russian]
models: [sonnet, opus]
version: "1.0"
language: ru
original: kafka
author: ssrjkk
---
# Контракты producer и consumer в Kafka

## Когда использовать

Для потоков, где важны явные правила порядка, повторной доставки и воспроизведения.

## Зависимости

```bash
python -m pip install confluent-kafka==2.14.2
```

## Быстрый старт

Сохраните как `demo.py` и запустите `python demo.py`. Локальный адрес служит заглушкой; реальные сообщения не отправляются.

```python
from confluent_kafka import Producer

client = Producer({
    "enable.idempotence": True,
    "acks": "all",
    "max.in.flight.requests.per.connection": 5,
    "log_level": 0,
})
# No bootstrap addresses, publish call, consumer, or broker.
assert isinstance(client, Producer)
print("Kafka producer configuration accepted")
```

## Примеры

```text
Callback доставки: подтверждение брокера или классифицированная ошибка.
Consumer: закончить надёжную запись результата до продвижения сохранённого offset.
```

## Пошагово

1. Выберите устойчивый ключ там, где нужен порядок по ключу. Kafka упорядочивает записи только внутри партиции.
2. Рассматривайте идемпотентность producer, acks, повторы, репликацию и min ISR вместе. Ни одна настройка не гарантирует отсутствие потерь.
3. Обрабатывайте ошибки callback и сообщения, оставшиеся после flush с таймаутом.
4. Для at-least-once фиксируйте только непрерывный обработанный диапазон и делайте внешние эффекты идемпотентными. Это не exactly-once. Для Kafka-to-Kafka объедините выходные события и offsets в транзакции и включите read_committed. Внешнему хранилищу нужны отдельные гарантии.

## Проверка

Локальный Python-клиент принимает параметры. Доставка, надёжность брокера, commit, транзакции, ребалансировка и пропускная способность не проверяются.

## Устранение неполадок

При росте lag проверьте время обработки, число consumers и партиций, повторы и ребалансировку. Не сбрасывайте offsets без согласованного плана воспроизведения.

## Первоисточники

- [Apache Kafka producer configs](https://kafka.apache.org/documentation/#producerconfigs)
- [Apache Kafka design and guarantees](https://kafka.apache.org/documentation/#semantics)
- [Confluent Python API](https://docs.confluent.io/platform/current/clients/confluent-kafka-python/html/index.html)
