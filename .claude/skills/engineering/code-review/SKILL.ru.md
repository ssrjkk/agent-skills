---
name: code-review
description: "Проверяйте изменение по его поведению и оставляйте приоритетные замечания с доказательствами."
category: engineering
tags: [code-review, engineering, russian]
models: [sonnet, opus]
version: 1.1
language: ru
original: code-review
author: ssrjkk
---

# Code Review

> Проверяйте изменения для пользователя, а не только строки diff.

## Быстрый старт
Выберите базу и смотрите diff от точки расхождения. Перед запуском тестов из ветки прочитайте, что они выполняют.

```bash
git diff origin/main...HEAD
git diff --check origin/main...HEAD
```

## Когда использовать
- Перед слиянием, особенно если меняются входные данные, инварианты или контракт.
- Чтобы отделить подтверждённые дефекты от вопросов и уборки.

## Лучшие практики
- Сверяйте поведение, тесты и зависимые вызовы. Укажите серьёзность, строку, воспроизводимое условие, эффект и направление правки.
- Проверяйте защитные границы, включая права и ограничения ресурсов. Чистый скан не доказывает безопасность.

## Зависимости
Git и Python 3.10+. Для примера не нужны сервер, зависимости или рабочие данные.

## Примеры
Сохраните оба файла локально. Это ошибка отчётности, а не уязвимость. Контракт: отсутствие наблюдений и измеренный ноль различаются.

`report.py`

```python
def average(total: float, sample_count: int) -> float | None:
    """Return None for no observations, or the measured average."""
    if sample_count == 0:
        return None
    return total / sample_count
```

`check_report.py`

```python
from report import average

assert average(0, 0) is None
assert average(0, 2) == 0, "Measured zero must remain a number"
assert average(15, 3) == 5
print("Report contract OK")
```

## По шагам
1. Временно замените `sample_count == 0` на `total == 0`: это дефект.
2. Запустите пример: проверка измеренного нуля должна упасть.
3. Верните исходную проверку: все условия должны пройти.

```bash
python3 check_report.py
```

## Проверка
Пример замечания: `report.py:3 [блокирует]` считает нулевую сумму двух измерений отсутствием наблюдений, и вызывающий код скрывает корректный отчёт. Ветвитесь по числу измерений и добавьте граничный тест. Проверки относятся только к этому контракту.

## Решение проблем
Если тесты не запустились, укажите причину и доступные статические факты. Не выдавайте подозрение за подтверждённый дефект.

[Google review guidance](https://google.github.io/eng-practices/review/reviewer/looking-for.html) · [Git diff](https://git-scm.com/docs/git-diff)
