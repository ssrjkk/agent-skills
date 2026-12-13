---
name: owasp-web-security
description: "Используйте OWASP Top 10:2025 как обзор рисков и связывайте защитные меры с доказательствами проверок."
category: security
tags: [owasp-web-security, security, russian]
models: [sonnet, opus]
version: 1.1.0
language: ru
original: owasp-web-security
author: ssrjkk
---
# Веб-безопасность по OWASP

## Когда использовать

- Ревью защит приложения перед релизом или изменением потоков данных.
- Top 10 не выдаёт сертификат и не заменяет проверку требований. Для последней выберите уместный объём ASVS.

## Зависимости

```bash
python --version
```

## Быстрый старт

Сохраните как `demo.py` и запустите команду ниже.

```python
from contextlib import closing
import sqlite3

def list_titles(db: sqlite3.Connection, locale: str) -> list[str]:
    rows = db.execute(
        "SELECT title FROM guides WHERE locale = ? ORDER BY title",
        (locale,),
    )
    return [title for (title,) in rows]

with closing(sqlite3.connect(":memory:")) as db:
    db.execute("CREATE TABLE guides (locale TEXT NOT NULL, title TEXT NOT NULL)")
    db.executemany("INSERT INTO guides VALUES (?, ?)", [
        ("en", "Getting started"), ("ru", "Начало работы"), ("en", "Reference"),
    ])
    assert list_titles(db, "en") == ["Getting started", "Reference"]
    assert list_titles(db, "ru") == ["Начало работы"]
    assert list_titles(db, "de") == []
print("Parameterized data layer OK")
```

```bash
python demo.py
```

## Примеры

```text
Запись проверки: требование, компонент, ответственный, дата, обычные и граничные проверки, остаточный риск.
Локальный пример: поиск по языку с передачей значения отдельным параметром.
```

## Пошагово

1. Опишите границы данных и доверия. Проверьте серверные права, сессии, формирование ответов, чувствительные данные и привилегированные операции.
2. Передавайте значения через параметры драйвера. Допустимые имена объектов держите фиксированными или выбирайте из конечного доверенного списка.
3. Проверьте стандартные средства фреймворка для экранирования шаблонов, проверки запросов и настройки сессий. Внешние назначения и сетевые правила задайте проверяемой конфигурацией.
4. Используйте проверенные зависимости, lockfile и воспроизводимые артефакты. Поддерживайте реестр и порядок обновлений.
5. Проверяйте политику нормальными и граничными тестами, записывайте доказательства и открытые риски.

## Проверка

- Пример SQLite проверяет обычную фильтрацию, многоязычные записи и пустой результат. Сайт или сканер не запускаются.
- Защиту фреймворка, развёртывания и эксплуатации проверяйте отдельно по требованиям нужной версии.

## Устранение неполадок

- Локальный тест проходит, а продакшен отличается: сравните конфигурацию, идентичность, права и версии зависимостей.
- Нет доказательства меры: пометьте её непроверенной и назначьте владельца.

## Первоисточники

- [OWASP Top 10:2025](https://top10.owasp.org/)
- [OWASP Application Security Verification Standard](https://owasp.org/www-project-application-security-verification-standard/)
- [Python sqlite3: bind values](https://docs.python.org/3/library/sqlite3.html#how-to-use-placeholders-to-bind-values-in-sql-queries)
