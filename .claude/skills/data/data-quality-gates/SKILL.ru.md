---
name: data-quality-gates
description: "Пропускайте набор данных через запускаемые проверки качества: схема и типы, уникальность, допустимые значения, диапазоны, ссылочная целостность и свежесть — с находками по строкам."
category: data
tags: [data-quality, data-engineering, validation, csv, freshness, referential-integrity, etl, audit]
models: [sonnet, opus, gpt-6, gemini-3, glm-5]
version: 1.0.0
created: 2026-12-21
updated: 2026-12-21
language: ru
original: data-quality-gates
author: ssrjkk
---

# Гейты качества данных

> Конвейер, молча принимающий плохие строки, хуже остановившегося: дашборд выглядит нормально, а каждое число на нём неверно.

## Быстрый старт
1. Опишите ожидания для набора данных: обязательные столбцы, типы, уникальные ключи, допустимые значения, диапазоны, ссылки и свежесть.
2. Сохраните `quality_gate.py` из раздела «Примеры» рядом с данными и запустите с явной датой отсчёта:
   `python quality_gate.py orders.csv customers.csv 2026-12-21`.
3. Сбои отправляйте в карантин с причинами, чините продюсера или ожидания и только потом пропускайте данные дальше.

## Когда использовать
- Когда загружаете CSV, выгрузки из баз или дампы API в хранилище, дашборд или ML-конвейер.
- Когда плохой деплой, баг с часовыми поясами или изменение схемы у поставщика могут показать людям неверные числа.
- Когда контракт данных между командой-продюсером и командой-потребителем нужен в виде исполняемых проверок, а не страницы в вики.
- Для SQL-преобразований смотрите `data/dbt` и `data/sql-querying`; для джойнов в pandas — `data/pandas`; для графиков — `data/data-visualization`.

## Лучшие практики
- **Пишите ожидания, а не надежды.** Семь проверок закрывают большинство производственных инцидентов: обязательные столбцы, типы, NOT NULL для ключей, уникальность, допустимые значения, диапазоны и ссылочная целостность — плюс свежесть и аномалии объёма.
- **Падайте громко и отдельно.** Гейт возвращает ненулевой код выхода, называет строку и столбец, а отклонённые строки пишет в файл или таблицу карантина с причиной. Никогда не удаляйте и не «приводите» плохие строки молча.
- **Типы проверяются, а не угадываются.** `"ten"` в столбце суммы — это сбой, а не ноль. Для денег в продакшене используйте десятичную арифметику (`decimal.Decimal`); в демо `float` только ради краткости.
- **Уникальность по настоящему ключу.** Проверяйте `order_id`, а не позицию строки; дубликат ключа обычно означает сломанный upsert или повторно доставленный файл. Явно решите, отклоняет ли гейт дубликат или оставляет первый, а остальные отправляет в карантин.
- **Ссылки должны разрешаться.** Каждый `customer_id` должен существовать в снимке клиентов, использованном для этой загрузки. Сироты либо отклоняются, либо ждут опаздывающего измерения, либо намеренно сводятся к члену «неизвестно» — решите один раз и закодируйте.
- **У свежести есть дата отсчёта.** Сравнивайте самый новый `updated_at` с явной датой отсчёта в UTC и заявленным SLA (например, семь дней). Никогда не вызывайте `date.today()` внутри проверки, которая должна быть воспроизводимой.
- **Допустимые значения — замкнутое множество.** Моделируйте `status` как перечисление в контракте; неожиданное значение вроде `shipped` — это изменение у продюсера, и оно должно останавливать загрузку, пока потребитель не согласится.
- **Следите за объёмом, а не только за строками.** Оповещайте, когда число строк выходит из обычного коридора (например, ±30 % от скользящей медианы) или файл пуст; прошедшая, но пустая загрузка — тихий сбой.
- **Тестируйте сами проверки.** Держите фикстуры с заведомо плохими строками (как в «Примерах») и убеждайтесь, что каждое правило срабатывает; гейт, который ни разу не падал в тесте, не упадёт и в продакшене.
- **Версионируйте контракт.** Когда продюсер добавляет столбец или меняет тип, поднимите версию контракта, сначала обновите гейт и только потом раскатывайте изменение продюсера.

## Зависимости
Для гейта нужен Python 3.10+ и стандартная библиотека (`csv`, `datetime`, `pathlib`); пакеты не нужны. Планировщик или оркестратор запускает его между извлечением и загрузкой.

## Примеры

Справочная таблица `customers.csv`:

```text
customer_id,name
C1,Ada Lovelace
C2,Grace Hopper
C3,Alan Turing
```

Плохая выгрузка `orders-weak.csv` с дубликатами, сиротой-клиентом, нечисловой суммой, отрицательной суммой, неизвестным статусом и устаревшими датами:

```text
order_id,customer_id,amount,status,updated_at
O-1001,C1,42.50,paid,2026-11-28
O-1001,C2,15.00,paid,2026-11-29
O-1002,C9,10.00,pending,2026-12-01
O-1003,C3,ten,paid,2026-12-01
O-1004,C1,-5.00,shipped,2026-12-02
O-1005,C2,99.99,paid,2026-12-02
```

Гейт `quality_gate.py`: код выхода 1 перечисляет каждую находку с номером строки; чистый набор печатает `Data quality gate OK` и число строк.

```python
from datetime import date, timedelta
from pathlib import Path
import csv
import sys

STATUSES = {"paid", "refunded", "pending"}
REQUIRED = ("order_id", "customer_id", "amount", "status", "updated_at")


def load(path: Path) -> tuple[list[str], list[dict[str, str]]]:
    with path.open(encoding="utf-8", newline="") as handle:
        reader = csv.DictReader(handle)
        return list(reader.fieldnames or []), list(reader)


def check_orders(orders_path: Path, customers_path: Path, as_of: date, max_age_days: int = 7) -> list[str]:
    problems: list[str] = []
    fields, rows = load(orders_path)
    for column in REQUIRED:
        if column not in fields:
            problems.append(f"schema: missing column {column}")
    if problems:
        return problems
    customer_fields, customer_rows = load(customers_path)
    customers = {row["customer_id"] for row in customer_rows} if "customer_id" in customer_fields else set()
    seen: set[str] = set()
    newest: date | None = None
    for number, row in enumerate(rows, 2):  # the header is row 1
        order_id = (row.get("order_id") or "").strip()
        if not order_id:
            problems.append(f"row {number}: order_id: missing value")
        elif order_id in seen:
            problems.append(f"row {number}: order_id: duplicate {order_id}")
        else:
            seen.add(order_id)
        customer = (row.get("customer_id") or "").strip()
        if customer not in customers:
            problems.append(f"row {number}: customer_id: {customer or 'empty'} does not exist in {customers_path.name}")
        raw_amount = (row.get("amount") or "").strip()
        try:
            amount = float(raw_amount)
        except ValueError:
            problems.append(f'row {number}: amount: expected a number between 0.01 and 100000, got "{raw_amount}"')
        else:
            if not 0.01 <= amount <= 100000:
                problems.append(f"row {number}: amount: {raw_amount} is outside 0.01..100000")
        status = (row.get("status") or "").strip()
        if status not in STATUSES:
            problems.append(f'row {number}: status: "{status}" is not one of {", ".join(sorted(STATUSES))}')
        stamp = (row.get("updated_at") or "").strip()
        try:
            day = date.fromisoformat(stamp)
        except ValueError:
            problems.append(f'row {number}: updated_at: expected YYYY-MM-DD, got "{stamp}"')
        else:
            newest = day if newest is None or day > newest else newest
    if not rows:
        problems.append("rows: the orders file has no data rows")
    elif newest is not None and newest < as_of - timedelta(days=max_age_days):
        problems.append(f"freshness: newest updated_at is {newest.isoformat()}, older than {max_age_days} days before {as_of.isoformat()}")
    return problems


if __name__ == "__main__":
    orders, customers, as_of = Path(sys.argv[1]), Path(sys.argv[2]), date.fromisoformat(sys.argv[3])
    found = check_orders(orders, customers, as_of)
    print("\n".join(found) if found else f"Data quality gate OK ({len(load(orders)[1])} rows)")
    raise SystemExit(1 if found else 0)
```

Что гейт печатает для плохой выгрузки и для чистой (`orders-ok.csv`), которая проходит:

```text
row 3: order_id: duplicate O-1001
row 4: customer_id: C9 does not exist in customers.csv
row 5: amount: expected a number between 0.01 and 100000, got "ten"
row 6: amount: -5.00 is outside 0.01..100000
row 6: status: "shipped" is not one of paid, pending, refunded
freshness: newest updated_at is 2026-12-02, older than 7 days before 2026-12-21

Clean extract orders-ok.csv:
order_id,customer_id,amount,status,updated_at
O-1001,C1,42.50,paid,2026-12-19
O-1002,C2,15.00,pending,2026-12-20
O-1003,C3,10.00,refunded,2026-12-20
O-1004,C1,5.00,paid,2026-12-20
O-1005,C2,99.99,paid,2026-12-20
Output: Data quality gate OK (5 rows)
```

## По шагам
1. Перечислите потребителей набора данных и что каждый из них предполагает: столбцы, ключ, диапазоны, свежесть, связанные таблицы.
2. Превратите каждое предположение в ожидание и выберите режим отказа: остановить загрузку, отправить строку в карантин или предупредить.
3. Реализуйте гейт рядом с конвейером и передавайте дату отсчёта явно, чтобы запуски были воспроизводимыми.
4. Сделайте фикстуры с плохими строками для каждого правила и убедитесь, что каждая находка срабатывает; чистую фикстуру держите как проходящий случай.
5. Запускайте гейт между извлечением и загрузкой; отклонённые строки с причинами пишите в карантин и оповещайте о сбое.
6. Добавьте проверки объёма и свежести поверх построчных правил: пустые или устаревшие данные проходят построчные проверки тривиально.
7. Версионируйте проверки вместе с контрактом; когда ожидание меняется, обновляйте гейт и фикстуры вместе.

## Валидация
- `python quality_gate.py orders-weak.csv customers.csv 2026-12-21` завершается с кодом 1 и шестью находками: дубликат `O-1001`, неизвестный клиент `C9`, нечисловая сумма `"ten"`, сумма `-5.00` вне диапазона, статус `"shipped"` и устаревшая свежесть на `2026-12-21`.
- `python quality_gate.py orders-ok.csv customers.csv 2026-12-21` завершается с кодом 0 и печатает `Data quality gate OK (5 rows)`.
- Отсутствующие обязательные столбцы останавливают запуск до построчных проверок (сначала схема); пустой файл падает на `rows`, а не проходит молча.
- Гейт детерминирован для фиксированной даты отсчёта и входных файлов; он не чинит и не приводит данные, а для денег в продакшене нужен `Decimal`.

## Решение проблем
- Гейт проходит, а дашборд врёт: проверьте объём и свежесть и убедитесь, что гейт запускается на том файле, который реально загружается, а не на вчерашней копии.
- Легитимная отрицательная сумма падает: замените диапазон правилом по статусу (возвраты отрицательные, оплаты положительные) и обновите фикстуры.
- Сироты блокируют каждую загрузку: отделите опаздывающие ссылки от действительно плохих ключей; держите сирот до следующей загрузки измерения, а не выбрасывайте.
- Свежесть падает каждые выходные: считайте SLA от расписания продюсера и явной метки времени отсчёта; никогда не используйте локальные часы раннера.
- Появился новый столбец у поставщика: гейт проходит, потому что проверяет только обязательные столбцы; решите, допустимы ли лишние столбцы, или падайте на неизвестных для строгих контрактов.
- Сравнения сумм расходятся на копейку: перейдите на `decimal.Decimal` и сравнивайте точные значения; `float` — только для урока.

## Первоисточники
- [Great Expectations: data quality in pipelines](https://docs.greatexpectations.io/docs/) · [dbt: data tests](https://docs.getdbt.com/docs/build/data-tests)
- [Soda: data quality documentation](https://docs.soda.io/) · [AWS Labs: Deequ for data quality at scale](https://github.com/awslabs/deequ)
- [Google SRE Book: data integrity](https://sre.google/sre-book/data-integrity/) · [Python csv module](https://docs.python.org/3/library/csv.html) · [Python decimal](https://docs.python.org/3/library/decimal.html)
