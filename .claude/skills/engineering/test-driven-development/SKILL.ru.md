---
name: test-driven-development
description: "Drive a behavior change with a red-green-refactor loop and a reproducible boundary regression."
category: engineering
tags: [test-driven-development, engineering, russian]
models: [sonnet, opus]
version: 1.1.0
language: ru
original: test-driven-development
author: ssrjkk
---
# Разработка через тестирование (TDD)

Меняй поведение по проверяемому циклу: красный, зелёный, рефакторинг. Красный тест полезен, только если он падает из-за нужного поведения, а не сломанного импорта или фикстуры.

## Упражнение: порог бесплатной доставки

Правило: доставка стоит 500 центов при сумме заказа меньше 2 500 центов; на границе и выше доставка бесплатна. Отрицательные суммы запрещены. Целые центы позволяют проверить границу точно.

Сохрани первый блок как `test_shipping.py`.

```python
import pytest

from shipping import shipping_cost


@pytest.mark.parametrize(
    ("subtotal", "expected"),
    [(2499, 500), (2500, 0), (2501, 0)],
    ids=["below-threshold", "at-threshold", "above-threshold"],
)
def test_shipping_cost(subtotal, expected):
    assert shipping_cost(subtotal) == expected


def test_negative_subtotal_is_rejected():
    with pytest.raises(ValueError, match="cannot be negative"):
        shipping_cost(-1)
```

**Красный:** сохрани второй блок как `shipping.py`, заменив `>=` на `>`. Запусти `python -m pytest -q`: должен упасть ровно сценарий `at-threshold`. Если pytest не смог собрать тесты, сначала исправь окружение.

**Зелёный:** верни `>=` и повтори запуск.

```python
def shipping_cost(subtotal_cents: int) -> int:
    if subtotal_cents < 0:
        raise ValueError("subtotal cannot be negative")
    return 0 if subtotal_cents >= 2500 else 500
```

**Рефакторинг:** вынеси порог и стоимость доставки в именованные константы без изменения поведения и повтори все четыре теста. Проверяй результат публичной функции, а не расположение констант.

## Когда этот подход полезен

- Начни с минимального наблюдаемого поведения. Воспроизведи баг до правки рабочего кода.
- Прежде чем менять незнакомый старый код, запиши тестами нужное поведение, которое должно сохраниться.
- Покрытие показывает выполненные строки. Проверка с намеренно изменённой границей доказывает, что тест ловит одну конкретную ошибку.

## Источники

- [Agile Alliance: TDD](https://agilealliance.org/glossary/tdd/)
- [pytest: параметризация](https://docs.pytest.org/en/stable/how-to/parametrize.html)
