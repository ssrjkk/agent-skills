---
name: pandas
description: "Validate joins and compute exact tabular totals without multiplying rows in pandas."
category: data
tags: [pandas, data, russian]
models: [sonnet, opus]
version: 1.1.0
language: ru
original: pandas
author: ssrjkk
---
# pandas

Собери отчёт по клиентам без размножения строк и с точными суммами в целых центах. Это компактное упражнение на объединения, а не тест скорости всех операций pandas.

## Быстрый старт

В виртуальном окружении установи pandas и сохрани следующий блок как `customer_report.py`.

```bash
python -m pip install "pandas>=2.2,<4"
python customer_report.py
```

## Когда использовать

- Нужно объединить таблицы в памяти по явному ключу и проверить число строк.
- Нужно свести операции в каждой таблице до одного уровня перед объединением.
- Если размер данных или диапазон сумм выходят за допущения примера, воспользуйся базой или обработкой по частям.

## Примеры

У Ada заказы на 1200 и 800 центов и возвраты на 300 и 200, итого 1500. У Lin итог 500. У Sam нет операций, но клиент остаётся в отчёте с нулями.

```python
import pandas as pd
from pandas.api.types import is_integer_dtype

KEY = "customer_id"


def totals(facts: pd.DataFrame, customers: pd.DataFrame, label: str) -> pd.DataFrame:
    if facts[KEY].isna().any() or not facts[KEY].isin(customers[KEY]).all():
        raise ValueError("fact without a known customer")
    cents = facts["amount_cents"]
    if not is_integer_dtype(cents) or cents.isna().any() or (cents < 0).any():
        raise ValueError("amount_cents must contain nonnegative integer cents")
    return (
        facts.groupby(KEY, as_index=False)["amount_cents"]
        .sum()
        .rename(columns={"amount_cents": label})
        .astype({label: "Int64"})
    )


def customer_report(customers: pd.DataFrame, orders: pd.DataFrame, refunds: pd.DataFrame) -> pd.DataFrame:
    if customers[KEY].isna().any():
        raise ValueError("missing customer ID")
    sales = totals(orders, customers, "gross_cents")
    credits = totals(refunds, customers, "refunded_cents")
    out = customers.merge(sales, on=KEY, how="left", validate="one_to_one")
    out = out.merge(credits, on=KEY, how="left", validate="one_to_one")
    money = ["gross_cents", "refunded_cents"]
    out[money] = out[money].fillna(0)
    out["net_cents"] = out["gross_cents"] - out["refunded_cents"]
    return out.sort_values(KEY, ignore_index=True)


def fixture() -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    people = pd.DataFrame({KEY: [1, 2, 3], "name": ["Ada", "Lin", "Sam"]})
    orders = pd.DataFrame({KEY: [1, 1, 2], "amount_cents": [1200, 800, 500]})
    refunds = pd.DataFrame({KEY: [1, 1], "amount_cents": [300, 200]})
    return people, orders, refunds


if __name__ == "__main__":
    result = customer_report(*fixture())
    assert result["net_cents"].tolist() == [1500, 500, 0]
    print(result.to_string(index=False))
```

## Пошагово

1. Зафиксируй ключ с обеих сторон и согласуй тип до объединения. Внешние идентификаторы могут начинаться с нулей, поэтому не превращай их автоматически в числа.
2. Явно обработай пропуски в ключах. В отличие от сравнения в SQL, при объединении pandas пустые ключи могут совпасть друг с другом.
3. Сначала агрегируй каждую таблицу операций. При объединении итогов с клиентами используй `validate="one_to_one"`: дубликат ID приведёт к ошибке, а не увеличит суммы.
4. Заполняй нулём только отсутствующие агрегаты. Не считай неизвестную или неверную сумму операции нулём. Тип `Int64` сохраняет целые центы в пределах знакового 64-битного диапазона.
5. Сверь число строк, клиентские записи без операций и независимые суммы. Строй выводы о пользе индексов или категориального типа по замерам на репрезентативных данных.

## Валидация

После запуска чистые суммы должны быть `1500, 500, 0`. Продублируй строку клиента и повтори запуск: объединение должно завершиться ошибкой. Пустой или неизвестный ключ операции тоже должен отклоняться. В боевой системе заранее проверяй допустимые диапазоны сумм и определяй, как учитывать возвраты без заказов.

## Источники

- [pandas merge: пропуски и проверка кратности](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.merge.html)
- [pandas: целочисленный тип с пропусками](https://pandas.pydata.org/docs/user_guide/integer_na.html)
- [То же упражнение в SQLite](https://ssrjkk.github.io/agent-skills/skills/sql-querying.html)
