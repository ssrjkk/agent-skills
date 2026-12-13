---
name: sqlite
description: "Use SQLite for embedded relational storage: schema, WAL mode, transactions, indexing, and performance. Use for local and mobile data layers."
category: database
tags: [sqlite, database, russian]
models: [sonnet, opus]
version: "1.1.0"
language: ru
original: sqlite
author: ssrjkk
updated: 2026-12-13
---
# SQLite

> Встраиваемая реляционная БД с явными транзакциями и одним писателем одновременно.

## Быстрый старт
```bash
python --version
```

## Когда использовать
- Локальные, настольные и мобильные приложения, которым нужна встраиваемая БД.
- При множестве писателей на разных хостах или общем хранилище предпочтительнее серверная БД.

## Лучшие практики
- WAL даёт читателю зафиксированный снимок на фоне записи. Он не допускает нескольких писателей одновременно и рассчитан на один хост.
- Включайте проверку внешних ключей для каждого соединения отдельно, до начала транзакции.
- Держите транзакции короткими и ограничивайте ожидание блокировки. Тайм-аут не гарантирует успех записи.
- WAL с synchronous=NORMAL может потерять недавние коммиты при сбое питания. Выбирайте долговечность явно.
- Не копируйте только основной файл работающей БД. Используйте API резервного копирования и проверяйте восстановленный файл.

## Зависимости
Для примера нужны Python 3.11+ и встроенная в него SQLite 3.37+ для STRICT. База временная; соединения закрываются явно. Утилита sqlite3 необязательна. Минимум 3.37 относится только к синтаксису STRICT, а не к безопасному выбору версии. Для реального WAL используйте актуальную сборку производителя с исправлением WAL-reset (SQLite 3.51.3+ или документированный бэкпорт).

```bash
python -c "import sqlite3; print(sqlite3.sqlite_version)"
```

## Примеры
```python
import sqlite3
from contextlib import closing
from pathlib import Path
from tempfile import TemporaryDirectory

assert sqlite3.sqlite_version_info >= (3, 37)
with TemporaryDirectory() as d:
    path = Path(d) / "demo.db"
    with closing(sqlite3.connect(path, timeout=0.05)) as db:
        assert db.execute("PRAGMA journal_mode=WAL").fetchone() == ("wal",)
        db.execute("PRAGMA foreign_keys=ON")
        db.executescript("""
            CREATE TABLE projects(id INTEGER PRIMARY KEY) STRICT;
            CREATE TABLE tasks(
                id INTEGER PRIMARY KEY,
                project_id INTEGER NOT NULL REFERENCES projects(id),
                title TEXT NOT NULL
            ) STRICT;
            CREATE INDEX tasks_project ON tasks(project_id);
        """)
        with db:
            db.execute("INSERT INTO projects VALUES (1)")
            db.execute("INSERT INTO tasks VALUES (?, ?, ?)", (1, 1, "First"))
        try:
            with db:
                db.execute("UPDATE tasks SET title='Temporary' WHERE id=1")
                db.execute("INSERT INTO tasks VALUES (2, 9, 'Invalid')")
        except sqlite3.IntegrityError:
            pass
        else:
            raise AssertionError("expected foreign-key rejection")

        with closing(sqlite3.connect(path, timeout=0.05)) as reader:
            db.execute("BEGIN IMMEDIATE")
            try:
                db.execute("UPDATE tasks SET title='Uncommitted' WHERE id=1")
                assert reader.execute("SELECT title FROM tasks").fetchone() == ("First",)
                try:
                    reader.execute("UPDATE tasks SET title='Second writer' WHERE id=1")
                except sqlite3.OperationalError as exc:
                    assert exc.sqlite_errorcode == sqlite3.SQLITE_BUSY
                else:
                    raise AssertionError("expected single-writer contention")
            finally:
                db.rollback()

        with closing(sqlite3.connect(Path(d) / "backup.db")) as restored:
            db.backup(restored)
            assert restored.execute("PRAGMA integrity_check").fetchone() == ("ok",)
            assert restored.execute("SELECT title FROM tasks").fetchall() == [("First",)]
print("SQLite rollback, WAL visibility and backup verified")
```

```bash
python demo.py
```

## Пошаговый процесс
1. Проверьте версии среды.
2. Сохраните полный пример в demo.py в пустом рабочем каталоге.
3. Запустите его и сопоставьте с ожидаемыми результатами.
4. Отделите допущения лаборатории от требований развёртывания.

## Валидация
Проверьте ошибку для отсутствующего родителя, отсутствие частичной записи после отката, видимость зафиксированного снимка во время записи, SQLITE_BUSY для второго писателя и корректность резервной копии. Это не нагрузочный тест.

## Решение проблем
- Если WAL не включается, проверьте, что БД находится в доступном для записи локальном файле, а не в памяти или на сетевом диске.
- При блокировке проверьте открытые транзакции и повторяйте операцию только с корректной границы транзакции. Ожидание помогает не во всех состояниях BUSY.
- Изучите EXPLAIN QUERY PLAN и измерьте влияние индекса на типовой нагрузке.
- [WAL](https://sqlite.org/wal.html), [SQLite pragmas](https://sqlite.org/pragma.html), [Python sqlite3](https://docs.python.org/3/library/sqlite3.html).
