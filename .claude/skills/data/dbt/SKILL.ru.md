---
name: dbt
description: 'Build and test SQL transformations with dbt. Includes an offline DuckDB walkthrough for incremental updates, seed tests, and rerun validation.'
category: data
tags: [dbt, data, russian]
models: [sonnet, opus]
version: 1.1
language: ru
original: dbt
author: ssrjkk
---
# Аналитическая инженерия с dbt

> Превращайте исходные строки в проверенные витрины. Начните с рабочего локального проекта.

## Быстрый старт
Для примера используйте Python 3.12 и новый рабочий каталог. DuckDB не требует сервера или учётных данных. Команды рассчитаны на Bash; в Windows можно использовать WSL или создать указанные файлы вручную и запустить dbt из этого каталога.

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install "dbt-core==1.12.8" "dbt-duckdb==1.11.1" "duckdb==2.0.1"
```

## Когда использовать
- Версионировать SQL-преобразования с явными зависимостями и тестами.
- Создать витрину с определённым зерном и бизнес-ключом.
- Проверить повторяемую сборку на отдельной цели перед переносом.
- Если задача не про SQL-преобразования, используйте отдельный инструмент загрузки или оркестрации.

## Лучшие практики

### Сначала контракт
- Начните с обычной таблицы или представления. Опишите зерно и поля, которые могут меняться.
- Используйте `ref()` для зависимостей dbt и `source()` для описанных внешних исходных таблиц.
- Добавьте проверки уникальности и отсутствия NULL в ключе, затем бизнес-ограничения. Тесты обнаруживают неверные данные, но не очищают их.
- Целые копейки в примере избегают погрешностей при сверке сумм.

### Проверяемые повторы
- Стратегии различаются между адаптерами: выберите поддерживающую обновления и проверьте работу с ключом на нужном движке.
- До инкрементальной записи уберите дубли во входе или отклоните неверные ключи. Согласуйте правило обновления с источником.
- Отдельно опишите запоздавшие записи и удаления. Водяной знак по времени события может пропустить старые записи; физическое удаление требует отдельного правила.
- Не сохраняйте токены и параметры доступа к хранилищу в репозитории. Локальному проекту секреты не нужны.

## Зависимости
Устанавливайте только адаптер выбранной базы. Офлайн-пример использует dbt Core 1.x с `dbt-duckdb`, BigQuery и PostgreSQL не нужны. Если есть сбой окружения, сначала сверьте версию и профиль.

```bash
dbt --version
```

## Примеры
Создайте новый каталог `orders-lab`. Пример специально перечитывает весь seed: он показывает идемпотентное обновление по ключу, а не эффективность на большой базе.

```bash
mkdir orders-lab && cd orders-lab || exit 1
mkdir models seeds
cat > dbt_project.yml <<'YAML'
name: orders_lab
version: '1.0.0'
config-version: 2
profile: orders_lab
model-paths: ["models"]
seed-paths: ["seeds"]
YAML
cat > profiles.yml <<'YAML'
orders_lab:
  target: dev
  outputs:
    dev:
      type: duckdb
      path: ./orders.duckdb
      schema: main
      threads: 1
YAML
cat > seeds/orders.csv <<'CSV'
order_id,amount_cents
A,150
B,125
CSV
cat > models/fct_orders.sql <<'SQL'
{{ config(materialized='incremental', unique_key='order_id', incremental_strategy='delete+insert') }}
select order_id, amount_cents from {{ ref('orders') }}
SQL
cat > models/sources_and_tests.yml <<'YAML'
version: 2
seeds:
  - name: orders
    columns:
      - name: order_id
        data_tests: [not_null, unique]
models:
  - name: fct_orders
    columns:
      - name: order_id
        data_tests: [not_null, unique]
      - name: amount_cents
        data_tests: [not_null]
YAML
```

Дважды соберите проект на одних данных:

```bash
export DBT_SEND_ANONYMOUS_USAGE_STATS=false
dbt build --profiles-dir . && dbt build --profiles-dir . || exit 1
python - <<'PYTHON'
import duckdb
with duckdb.connect("orders.duckdb", read_only=True) as con:
    print(con.execute("select count(*), sum(amount_cents) from main.fct_orders").fetchone())
PYTHON
```

Сумма двух строк должна остаться 275 копеек. Для проверки позднего исправления измените сумму A со 150 до 200, снова выполните `dbt build --profiles-dir .` и повторите запрос проверки. Итог: два заказа и 325 копеек. Удалённые из seed строки инкрементальная сборка здесь не удаляет.

## Пошаговый процесс
1. Определите зерно, ключ и денежную единицу.
2. Создайте локальный профиль и небольшой понятный seed.
3. Напишите модель, затем тесты схемы и бизнес-ограничений.
4. Сравните результаты первого и второго запуска на одних данных.
5. Измените одну запись и проверьте, что ключ обновился без дубля.
6. До продакшена согласуйте правила времени, удаления и стоимость запросов.

## Валидация
- `dbt build` выполняет seed, модель и проверки без учётных данных.
- Повтор одинакового входа даёт две строки и 275 копеек. После обновления A остаются две строки, сумма становится 325.
- Пропуск ключа или дубль seed блокируется проверками до построения витрины.
- При смене адаптера перепроверьте стратегию и схему.
- Пример доказывает корректность учебного набора, а не производительность хранилища.

## Решение проблем
- Не найден профиль: запускайте из `orders-lab` с `--profiles-dir .`.
- Дубли или неверная сумма: проверьте входные тесты, зерно и стратегию адаптера.
- Удалённые строки остались: задайте правило удаления или контролируемый полный пересчёт на отдельной цели.
- Источники: [dbt seeds](https://docs.getdbt.com/docs/build/seeds), [инкрементальные модели](https://docs.getdbt.com/docs/build/incremental-models), [адаптер DuckDB](https://github.com/duckdb/dbt-duckdb).
