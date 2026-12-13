---
name: apache-spark
description: 'Build and verify Apache Spark DataFrame transformations. Includes a runnable local PySpark fixture for joins, grain, and query plans.'
category: data
tags: [apache-spark, data, russian]
models: [sonnet, opus]
version: 1.1
language: ru
original: apache-spark
author: ssrjkk
---
# Apache Spark

> Проверьте зерно и итоги Spark-задачи локально, прежде чем переносить её в кластер.

## Быстрый старт
Возьмите Python 3.12 и рабочий Java 21, затем установите проверенную версию PySpark в отдельное окружение. Запускайте из каталога с правом записи. В примере два локальных рабочих потока, распределённое хранилище не нужно.

```bash
java -version
python -m venv .venv
source .venv/bin/activate
python -m pip install "pyspark==4.3.0"
```

Для другой версии Python, Java или Spark сверяйтесь с инструкцией к нужной версии. В контейнере подбирайте размер JVM по доступной памяти, а не копируйте настройки кластера.

## Когда использовать
- Нужны параллельные или распределённые чтение, JOIN и агрегация.
- Нужно проверить зерно и корректность задачи до увеличения ресурсов.
- Нужно сравнить план и метрики на характерной нагрузке.
- Для задачи, помещающейся локально, сначала сравните с более простым движком: планирование Spark тоже стоит ресурсов.

## Лучшие практики

### Сначала корректность
- Явно задавайте схему входа и ожидаемое зерно до каждого JOIN. Проверяйте несопоставленные ключи вместо тихого отбрасывания.
- Агрегируйте независимые связи один-ко-многим до общего зерна перед объединением итогов.
- Задавайте часовые пояса, храните деньги в целых минимальных единицах или decimal и используйте стабильные фикстуры.
- Собирайте в драйвер только заведомо малый результат. Не вызывайте `collect()` для неограниченного объёма.

### Измерение и эксплуатация
- Посмотрите `explain("formatted")`, затем измерьте чтение, shuffle, перекос и spill.
- Подсказка broadcast реплицирует данные: проверьте запас памяти. Кешируйте только повторно используемые результаты и освобождайте их.
- Меняйте партиции и устраняйте перекос по измеренным задачам, а не по универсальному числу.
- Для стриминга отдельно определите checkpoint, режим вывода и семантику приёмника. Пакетный пример этих гарантий не проверяет.

## Зависимости
Проверено на PySpark 4.3.0, Java 21 и Python 3.12. Не нужны pandas и отдельное хранилище метаданных. Если Spark не разрешает имя машины, привяжите драйвер локального примера только к loopback.

```bash
export SPARK_LOCAL_IP=127.0.0.1
```

## Примеры
Сохраните блок в `totals.py`. У одного заказа два платежа и две отправки; JOIN сырых таблиц удвоил бы обе суммы. Второй заказ не имеет платежей и должен остаться в результате.

```python
from pyspark.sql import SparkSession, functions as F

spark = (
    SparkSession.builder.master("local[2]")
    .appName("order-grain")
    .config("spark.ui.enabled", "false")
    .config("spark.sql.shuffle.partitions", "2")
    .getOrCreate()
)
try:
    orders = spark.createDataFrame([("A",), ("B",)], "order_id string")
    payments = spark.createDataFrame(
        [("A", 100), ("A", 50)], "order_id string, cents long"
    )
    shipments = spark.createDataFrame(
        [("A", "S1"), ("A", "S2")], "order_id string, shipment_id string"
    )
    paid = payments.groupBy("order_id").agg(F.sum("cents").alias("paid_cents"))
    sent = shipments.groupBy("order_id").agg(F.count("*").alias("shipments"))
    result = orders.join(paid, "order_id", "left").join(sent, "order_id", "left")
    result = result.fillna({"paid_cents": 0, "shipments": 0}).orderBy("order_id")
    result.explain("formatted")
    rows = [tuple(row) for row in result.collect()]  # bounded two-row fixture
    assert rows == [("A", 150, 2), ("B", 0, 0)], rows
    print(rows)
finally:
    spark.stop()
```

```bash
python totals.py
```

У заказа A ожидаются 150 копеек и две отправки, заказ B остаётся с нулями. План показывает операции, а не результат бенчмарка.

## Пошаговый процесс
1. Зафиксируйте зерно выхода и бизнес-ключ каждого источника.
2. Сделайте фикстуру с отсутствующей связью и риском JOIN многие-ко-многим.
3. До запуска посчитайте ожидаемые числа вручную.
4. Агрегируйте независимые сущности и объедините уже сокращённые результаты.
5. При оптимизации реальных данных сохраните план и метрики ресурсов.
6. Оставьте фикстуру в регрессии при любых изменениях.

## Валидация
- Пример проверяет две упорядоченные строки и останавливает Spark-сессию.
- Отсутствие связи не удаляет второй заказ.
- Суммы выражены в целых копейках и не удваиваются из-за дочерних записей.
- Локальный результат не доказывает параметры реального кластера и корректность стриминга.

## Решение проблем
- Ошибка Java gateway: проверьте совместимый JDK, `JAVA_HOME` и разрешение локального имени.
- Правильная, но медленная задача: сравнивайте план и фактические метрики до добавления подсказок.
- [Установка PySpark](https://spark.apache.org/docs/latest/api/python/getting_started/install.html), [настройка Spark SQL](https://spark.apache.org/docs/latest/sql-performance-tuning.html).
