---
name: sql-querying
description: "Build and verify SQLite joins and aggregates without multiplying independent facts."
category: data
tags: [sql-querying, data, russian]
models: [sonnet, opus]
version: 1.1.0
language: ru
original: sql-querying
author: ssrjkk
---
# SQL-запросы

Собери отчёт с одной строкой на клиента, даже если у него несколько заказов и возвратов. Примеры используют SQLite через Python; сервер базы данных не нужен.

## Быстрый старт

Сохрани примеры как `fixture.sql`, `report.sql` и `run_sql.py` в одной папке. Запусти:

```bash
python run_sql.py
```

## Когда использовать

- Нужно свернуть независимые таблицы событий до одного уровня, например одной строки на клиента.
- Нужно сверить суммы с исходниками и поймать незаметное размножение строк при объединении.
- Для работы с календарём, приведений типов и настройки плана запроса используй документацию своего диалекта.

## Примеры

### `fixture.sql`

```sql
PRAGMA foreign_keys = ON;
CREATE TABLE customers (
    customer_id INTEGER PRIMARY KEY,
    name TEXT NOT NULL
);
CREATE TABLE orders (
    order_id INTEGER PRIMARY KEY,
    customer_id INTEGER NOT NULL REFERENCES customers(customer_id),
    amount_cents INTEGER NOT NULL CHECK (amount_cents >= 0)
);
CREATE TABLE refunds (
    refund_id INTEGER PRIMARY KEY,
    customer_id INTEGER NOT NULL REFERENCES customers(customer_id),
    amount_cents INTEGER NOT NULL CHECK (amount_cents >= 0)
);

INSERT INTO customers VALUES (1, 'Ada'), (2, 'Lin'), (3, 'Sam');
INSERT INTO orders VALUES (10, 1, 1200), (11, 1, 800), (12, 2, 500);
INSERT INTO refunds VALUES (30, 1, 300), (31, 1, 200);
```

### `report.sql`

```sql
WITH order_totals AS (
    SELECT customer_id, SUM(amount_cents) AS gross_cents
    FROM orders
    GROUP BY customer_id
),
refund_totals AS (
    SELECT customer_id, SUM(amount_cents) AS refunded_cents
    FROM refunds
    GROUP BY customer_id
)
SELECT c.customer_id, c.name,
       COALESCE(o.gross_cents, 0) AS gross_cents,
       COALESCE(r.refunded_cents, 0) AS refunded_cents,
       COALESCE(o.gross_cents, 0) - COALESCE(r.refunded_cents, 0) AS net_cents
FROM customers AS c
LEFT JOIN order_totals AS o ON o.customer_id = c.customer_id
LEFT JOIN refund_totals AS r ON r.customer_id = c.customer_id
ORDER BY c.customer_id
```

### `run_sql.py`

```python
import sqlite3
from pathlib import Path

root = Path(__file__).resolve().parent
connection = sqlite3.connect(":memory:")
try:
    connection.executescript((root / "fixture.sql").read_text(encoding="utf-8"))
    query = (root / "report.sql").read_text(encoding="utf-8")
    for line in connection.execute(query):
        print(*line, sep=" | ")
finally:
    connection.close()
```

## Пошагово

1. Определи уровень отчёта: одна строка на ID клиента, а не на отображаемое имя.
2. До объединения сверни каждую таблицу событий до этого уровня. У Ada два заказа и два возврата. Объединение исходных строк даёт четыре комбинации и удваивает обе суммы.
3. Начинай с клиентов и используй левые объединения. Фильтр по необязательной таблице во внешнем `WHERE` может убрать строки без совпадения. Применяй его внутри нужного CTE или в условии соединения.
4. Заменяй пропуск агрегата нулём, только если это означает отсутствие операций по правилам предметной области. Сами суммы здесь целые центы без пропусков.
5. Проверь порядок сортировки, количество строк и независимые суммы. Изучай план на репрезентативных данных, прежде чем обещать ускорение.

## Валидация

Ожидаются ровно эти строки:

```text
1 | Ada | 2000 | 500 | 1500
2 | Lin | 500 | 0 | 500
3 | Sam | 0 | 0 | 0
```

Независимо сложи заказы (2500) и возвраты (500). Разница (2000) совпадает с итогом по клиентам. Наивный двойной `LEFT JOIN` выдаёт Ada 3000 вместо 1500. `DISTINCT` по сумме не исправляет проблему: разные операции могут стоить одинаково.

## Источники

- [SQLite: SELECT и объединения](https://www.sqlite.org/lang_select.html)
- [SQLite: агрегатные функции](https://www.sqlite.org/lang_aggfunc.html)
- [То же упражнение на pandas](https://ssrjkk.github.io/agent-skills/skills/pandas.html)
