---
name: clean-architecture
description: "Structure codebases with clean architecture: layers, dependency rule, use cases, ports and adapters. Use for maintainable large codebases."
category: engineering
tags: [clean-architecture, engineering, russian]
models: [sonnet, opus]
version: "1.1.0"
language: ru
original: clean-architecture
author: ssrjkk
---
# Чистая архитектура

Изолируйте бизнес-правила от ввода-вывода: зависимости исходного кода направлены внутрь. Фреймворк, DI-контейнер и заданное число слоёв не обязательны.

## Быстрый старт

Для примера нужен Python 3.10+. Создайте три модуля в новой папке. Домен не знает о хранении, прикладной сценарий владеет нужным ему портом, а внешний слой подставляет адаптер.

## Когда использовать

- Выделяйте границы, когда бизнес-логика живёт дольше базы и интерфейсов или когда реальный ввод-вывод делает тесты дорогими.
- Для простого CRUD может хватить функции и тестируемой границы доступа к данным. Не добавляйте пустые слои.

## Порядок работы

1. Выберите инвариант и выразите его в домене независимо от HTTP и хранения.
2. Задайте исходящую зависимость сценария прикладным портом. Не включайте в контракт типы транспорта и хранилища.
3. Реализуйте внешние адаптеры и создавайте их рядом с точкой входа. Передавайте зависимости явно.
4. Тестируйте ядро без инфраструктуры. Для реальных адаптеров добавьте контрактные или интеграционные тесты и проверяйте направление импортов в CI.

## Примеры

Сохраните блоки по именам файлов в первой строке. Адаптер в памяти здесь служит только тестовой заменой базы.

```python
# domain.py
from dataclasses import dataclass


@dataclass(frozen=True)
class Order:
    amounts_cents: tuple[int, ...]

    def __post_init__(self) -> None:
        if not self.amounts_cents or any(value <= 0 for value in self.amounts_cents):
            raise ValueError("order needs positive amounts")

    @property
    def total_cents(self) -> int:
        return sum(self.amounts_cents)
```

```python
# application.py
from typing import Protocol

from domain import Order


class OrderWriter(Protocol):
    def save(self, order: Order) -> None: ...


def create_order(amounts_cents: tuple[int, ...], writer: OrderWriter) -> Order:
    order = Order(amounts_cents)
    writer.save(order)
    return order
```

```python
# test_ordering.py
import unittest

from application import create_order
from domain import Order


class MemoryWriter:
    def __init__(self) -> None:
        self.orders: list[Order] = []

    def save(self, order: Order) -> None:
        self.orders.append(order)


class OrderingTests(unittest.TestCase):
    def test_saves_exact_amount_and_rejects_invalid_order(self) -> None:
        writer = MemoryWriter()
        order = create_order((101, 202), writer)
        self.assertEqual(order.total_cents, 303)
        self.assertEqual(writer.orders, [order])

        for invalid in ((), (0,), (12, -1)):
            with self.assertRaises(ValueError):
                create_order(invalid, writer)
            self.assertEqual(writer.orders, [order])
```

## Проверка

- Запустите `python -m unittest -v test_ordering`. Проверьте точную арифметику и то, что валидация происходит до записи.
- Проверяйте импорты отдельно от поведения. Пример покрывает только импорты указанных модулей и поведение в памяти, но не транзакции или повторы в реальной БД.

## Диагностика

- Тип HTTP или базы проник в ядро: преобразуйте его на границе адаптера в простой вход или результат прикладного сценария.
- Репозиторий превратился в универсальный CRUD: оставьте только операции, нужные сценарию.
- Адаптер проходит успешный сценарий, но ломается на повторе: определите владельца транзакции, правила идемпотентности и протестируйте реальную БД.

## Источники

- [Роберт Мартин: чистая архитектура](https://blog.cleancoder.com/uncle-bob/2012/08/13/the-clean-architecture.html)
- [Python typing.Protocol](https://docs.python.org/3/library/typing.html#typing.Protocol)
