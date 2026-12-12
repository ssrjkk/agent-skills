---
name: pytest
description: "Test observable Python behavior with pytest: boundary cases, isolated fixtures, async results, and mocked dependencies. Start with examples that run without a service."
category: qa
tags: [pytest, python, testing, fixtures, mocking, parametrize, coverage]
models: [sonnet, opus, gpt-6, gemini-3, glm-5]
version: 1.1.0
created: 2026-09-26
updated: 2026-12-12
language: ru
original: pytest
author: ssrjkk
---
# pytest

> Тестируйте поведение, которое может сломаться, а не просто строку, которую можно выполнить.

## Быстрый старт

В активированном виртуальном окружении установите pytest. Скопируйте все четыре Python-блока из раздела «Примеры» по порядку в один файл `test_checkout.py`. Запустите команды из папки с этим файлом.

```bash
python -m pip install pytest
python -m pytest -q test_checkout.py
```

Ожидаемый результат: **7 passed**. В `shipping_fee` замените `>= 3000` на `> 3000` и повторите запуск. Должен упасть только `test_shipping_fee[at-threshold]`. Верните исходное условие. Падение показывает, что тест находит ошибку ровно на пороге бесплатной доставки.

## Когда использовать

- Модульные тесты для правил и граничных случаев.
- Локальные интеграционные тесты для хранения данных или взаимодействия компонентов.
- Регрессионные тесты, которые воспроизводят конкретную ошибку до исправления.
- Проверка асинхронного поведения без запросов к реальному API.

## Лучшие практики

- Назовите ожидаемое поведение, подготовьте входные данные, вызовите код и проверьте наблюдаемый результат.
- Параметризуйте границы и ошибки; задавайте понятные имена сценариев.
- По умолчанию создавайте фикстуру на каждый тест. Делите ресурс между тестами, только если понятно, как очищать и изолировать состояние.
- Не привязывайте модульные тесты к сети и окружению. Если тест специально проверяет запись в файл, используйте `tmp_path`.
- Подменяйте зависимость на границе, а вызывайте настоящий код приложения. Проверяйте, что он возвращает или отправляет.

## Зависимости

Для примеров нужны только pytest и стандартная библиотека Python. Если проект использует pytest-cov, измеряйте покрытие реального пакета: замените `your_package` на его имя при импорте.

```bash
python -m pip install pytest-cov
python -m pytest tests/ --cov=your_package --cov-report=term-missing
```

Покрытие показывает, какой код не выполнялся, но не доказывает, что тест заметит неверный результат.

## Примеры

```python
import pytest


def shipping_fee(subtotal: int) -> int:
    if subtotal < 0:
        raise ValueError("negative subtotal")
    return 0 if subtotal >= 3000 else 299


@pytest.mark.parametrize(
    "subtotal, expected",
    [(2999, 299), (3000, 0), (3001, 0)],
    ids=["below-threshold", "at-threshold", "above-threshold"],
)
def test_shipping_fee(subtotal, expected):
    assert shipping_fee(subtotal) == expected


def test_negative_subtotal_is_rejected():
    with pytest.raises(ValueError, match="negative subtotal"):
        shipping_fee(-1)
```

```python
import sqlite3
from contextlib import closing


@pytest.fixture
def orders_db(tmp_path):
    database = tmp_path / "orders.db"
    with closing(sqlite3.connect(database)) as conn:
        conn.execute("CREATE TABLE orders (total INTEGER)")
        yield conn, database


def test_order_is_stored(orders_db):
    conn, database = orders_db
    with conn:
        conn.execute("INSERT INTO orders VALUES (?)", (3000,))
    with closing(sqlite3.connect(database)) as reopened:
        assert reopened.execute("SELECT total FROM orders").fetchall() == [(3000,)]
```

```python
import asyncio


async def checkout_summary():
    await asyncio.sleep(0)
    return {"shipping": shipping_fee(3001)}


def test_checkout_summary():
    assert asyncio.run(checkout_summary()) == {"shipping": 0}
```

```python
from unittest.mock import Mock


def show_shipping(subtotal, send):
    fee = shipping_fee(subtotal)
    send({"shipping": fee})
    return fee


def test_show_shipping_sends_calculated_fee():
    send = Mock()
    assert show_shipping(2999, send) == 299
    send.assert_called_once_with({"shipping": 299})
```

## Пошаговое руководство

1. Опишите ожидаемое поведение, которое заметит пользователь.
2. Напишите минимальный тест, воспроизводящий ошибку. Убедитесь, что он упал по ожидаемой причине.
3. Исправьте поведение и повторите тест вместе с соседними граничными случаями.
4. Вынесите подготовку ресурса в фикстуру, если она нужна нескольким тестам.
5. Запускайте полный набор в CI. Проверки реальных сервисов держите отдельно от автономных тестов.

## Валидация

- В демо проходит весь набор, а смена условия на границе ломает ровно один тест.
- Тесты проверяют возвращаемые значения, сохранённые данные или вызовы, сделанные настоящим кодом приложения.
- В демо нет сетевых запросов, общей базы данных и жёстко заданных путей.

## Устранение неполадок

- `-x` останавливает запуск на первой ошибке. Это не полный прогон.
- `--ff` запускает прошлые падения первыми и использует кеш pytest. `--lf` оставляет только прошлые падения; после отладки прогоните весь набор.
- Если в проекте асинхронными тестами управляет pytest-asyncio, используйте его `@pytest.mark.asyncio`, а не `asyncio.run()` внутри асинхронного теста.
- Первоисточники: [параметризация](https://docs.pytest.org/en/stable/how-to/parametrize.html), [фикстуры](https://docs.pytest.org/en/stable/how-to/fixtures.html), [кеш](https://docs.pytest.org/en/stable/how-to/cache.html).
