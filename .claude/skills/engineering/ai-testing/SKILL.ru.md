---
name: ai-testing
description: "Review AI-assisted test proposals against independent expectations and deliberate local regressions."
category: engineering
tags: [ai-testing, engineering, russian]
models: [sonnet, opus]
version: 1.1.0
language: ru
original: ai-testing
---
# Тестирование с помощью ИИ

Пусть модель предлагает сценарии, а не решает, что код работает правильно. Ожидаемый результат бери из спецификации или авторитетного примера, независимо от реализации. Не запускай автоматически сгенерированный код и не устанавливай предложенные моделью пакеты.

## Быстрый старт

Попроси перечислить входные данные и объяснить, зачем нужен каждый сценарий. Правило упражнения: ограничить целое количество диапазоном от 1 до 10 включительно. Нужен хотя бы один вход ниже, внутри и выше диапазона. Передавай минимальную обезличенную спецификацию, если у тебя нет разрешения отправлять исходники.

| Кандидаты | Принять? | Почему |
| --- | --- | --- |
| Только количества 1, 5, 10 | Нет | Все допустимые значения пройдут, даже если ограничение случайно убрали. |
| Количества 0, 1, 5, 10, 11 с независимо проверенными ответами | Да | Проверяются обе границы и неизменность допустимых значений. |

## Пример

Сохрани как `test_quantity.py` и запусти `python -m pytest -q test_quantity.py`. Две заведомо неправильные реализации здесь нужны только для локального сравнения. В своём проекте выбери характерные изолированные регрессии.

```python
import pytest


def clamp_quantity(quantity: int) -> int:
    return min(10, max(1, quantity))


THIN = [(1, 1), (5, 5), (10, 10)]
REVIEWED = [(0, 1), *THIN, (11, 10)]


@pytest.mark.parametrize(("quantity", "expected"), REVIEWED)
def test_quantity_contract(quantity, expected):
    assert clamp_quantity(quantity) == expected


def missing_lower_bound(quantity: int) -> int:
    return min(10, quantity)


def missing_upper_bound(quantity: int) -> int:
    return max(1, quantity)


@pytest.mark.parametrize("candidate", [missing_lower_bound, missing_upper_bound])
def test_thin_suite_misses_each_known_bug(candidate):
    assert all(candidate(quantity) == expected for quantity, expected in THIN)


@pytest.mark.parametrize(
    ("candidate", "rejected_inputs"),
    [(missing_lower_bound, [0]), (missing_upper_bound, [11])],
)
def test_reviewed_suite_catches_each_known_bug(candidate, rejected_inputs):
    assert [quantity for quantity, expected in REVIEWED if candidate(quantity) != expected] == rejected_inputs
```

Должно пройти девять тестов. Пример показывает, что слабый набор пропускает обе ошибки, а проверенный ловит обе. Это не поиск всех возможных ошибок и не сравнение качества моделей.

## Чек-лист проверки

1. Зафиксируй нужное поведение и источник ожидаемого результата. Не вычисляй правильный ответ той же функцией, которую тестируешь.
2. Оставляй только сценарии с содержательным утверждением, причиной и управляемыми входными данными. Сверь использованные API тестового фреймворка с документацией.
3. Запусти вручную вычитанные тесты в изолированном окружении. Не записывай сырые ответы модели в проект и не включай автоматическую перегенерацию тестов при падении покрытия.
4. Добавь контрольную ошибку: проверенный набор обязан её поймать. Оценка модели и покрытие строк не заменяют это доказательство.

## Источники

- [pytest: параметризация](https://docs.pytest.org/en/stable/how-to/parametrize.html)
- [pytest: утверждения](https://docs.pytest.org/en/stable/how-to/assert.html)
