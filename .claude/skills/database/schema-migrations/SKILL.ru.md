---
name: schema-migrations
description: "Проводите миграции схемы базы данных безопасно: фазы expand/contract, таблица версий, пакетный бэкфилл и репетиция отката, запускаемая на SQLite."
category: database
tags: [database, migrations, schema, sqlite, sql, zero-downtime, backfill, deploy]
models: [sonnet, opus, gpt-6, gemini-3, glm-5]
version: 1.0.0
created: 2026-12-21
updated: 2026-12-21
language: ru
original: schema-migrations
author: ssrjkk
---

# Миграции схемы

> Миграция — это деплой, а не скрипт: она выполняется, пока живы и старый, и новый код, на данных, которых вы не видите, и без второго шанса взять ту же блокировку.

## Быстрый старт
1. Назовите изменение и разделите его на фазы expand (добавить рядом), migrate (бэкфилл пакетами) и contract (убрать старую форму).
2. Сохраните `migrate.py` из раздела «Примеры» рядом с записями `0001…`, `0002…`; каждая запись идёт в своей транзакции и фиксируется в `schema_migrations`.
3. Запустите дважды: второй запуск обязан сообщить `applied: none`; отрепетируйте упавшую миграцию на копии и убедитесь, что транзакция откатилась.

## Когда использовать
- Когда добавляете столбец, индекс, ограничение или таблицу в базу, которая уже обслуживает трафик.
- Когда изменение требует бэкфилла строк, переименования столбца или ужесточения ограничения.
- Когда фреймворк миграций есть, но никто не репетировал сбой, откат и повторный запуск.
- Для команд миграций конкретной ORM смотрите `database/prisma-orm`; для проектирования запросов — `database/postgresql`, `database/mysql` или `database/sqlite`.

## Лучшие практики
- **Миграции только дописываются.** Никогда не редактируйте и не переставляйте применённую миграцию; добавляйте новую. Используйте упорядоченные имена (`0001_create_accounts`) или метки времени и одно логическое изменение на файл.
- **Два деплоя, три фазы.** Expand: добавьте новый nullable-столбец, таблицу или индекс, пока старый код их игнорирует. Migrate: бэкфилл и двойная запись. Contract: уберите старое чтение, затем старый столбец или таблицу в следующем деплое. Никогда не соединяйте разрушительное изменение с кодом, который перестаёт использовать старую форму, в одном релизе.
- **Бэкфилл ограниченными пакетами.** `UPDATE … WHERE new IS NULL LIMIT 1000` (или по keyset-пагинации), коммит на пакет, троттлинг и возобновляемость; никогда не запускайте один безграничный `UPDATE` по большой таблице в удерживаемой транзакции.
- **Уважайте блокировки и правила DDL.** Ставьте `lock_timeout` и `statement_timeout` в PostgreSQL до DDL, создавайте индексы через `CREATE INDEX CONCURRENTLY` вне транзакции и помните, что DDL в MySQL не транзакционный, а в SQLite и PostgreSQL — транзакционный.
- **Записывайте применённые версии.** Таблица `schema_migrations` с именем миграции и временем делает запуски идемпотентными и проверяемыми; раннер пропускает уже применённое и применяет остальное по порядку.
- **Сбой — часть теста.** Отрепетируйте падающий оператор на копии: миграция должна откатиться целиком, оставить записанной предыдущую версию и не создать полуготовых объектов.
- **Проверяйте после деплоя.** Сверяйте применённые версии, число строк, число NULL и наличие ограничений; оповещайте о сбоях, а не читайте логи после инцидента.
- **Берегите данные.** Не копируйте персональные данные в скрипты и логи; разрушительным миграциям нужны проверенная резервная копия и репетиция восстановления, а откат — это исправление вперёд или восстановление, а не отредактированная миграция.

## Зависимости
Python 3.10+ и стандартная библиотека `sqlite3` для запускаемого примера. Производственные правила одинаково относятся к PostgreSQL и MySQL, чьи детали DDL отличаются от SQLite.

## Примеры

Три фазы для нового столбца `display_name` и ограничения на план:

```text
Phase 1 expand   add display_name as a nullable column; old code keeps working
                 deploy the code that writes display_name alongside the old source
Phase 2 migrate  backfill display_name in batches (WHERE display_name IS NULL)
                 verify null counts; switch reads to display_name
Phase 3 contract create the new table/constraint, copy rows, drop and rename in a later deploy
                 remove the old writes first; keep the previous app version compatible
Never combine phase 3 with the release that stops writing the old column.
```

`migrate.py`: одна транзакция на миграцию, таблица версий, идемпотентные повторы и откат при сбое.

```python
import sqlite3
import sys

MIGRATIONS = (
    ("0001_create_accounts", (
        "CREATE TABLE accounts (id INTEGER PRIMARY KEY, email TEXT NOT NULL, plan TEXT NOT NULL DEFAULT 'free')",
        "CREATE UNIQUE INDEX accounts_email ON accounts (email)",
    )),
    ("0002_add_display_name", (
        "ALTER TABLE accounts ADD COLUMN display_name TEXT",
        "UPDATE accounts SET display_name = substr(email, 1, instr(email, '@') - 1) WHERE display_name IS NULL",
    )),
    ("0003_plan_check", (
        "CREATE TABLE accounts_new (id INTEGER PRIMARY KEY, email TEXT NOT NULL, display_name TEXT, "
        "plan TEXT NOT NULL DEFAULT 'free' CHECK (plan IN ('free', 'team', 'business')))",
        "INSERT INTO accounts_new (id, email, display_name, plan) SELECT id, email, display_name, plan FROM accounts",
        "DROP TABLE accounts",
        "ALTER TABLE accounts_new RENAME TO accounts",
        "CREATE UNIQUE INDEX accounts_email ON accounts (email)",
    )),
)


def applied(conn: sqlite3.Connection) -> set[str]:
    conn.execute("CREATE TABLE IF NOT EXISTS schema_migrations (name TEXT PRIMARY KEY, applied_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP)")
    return {row[0] for row in conn.execute("SELECT name FROM schema_migrations")}


def apply(conn: sqlite3.Connection, migrations=MIGRATIONS) -> list[str]:
    """Apply pending migrations in order, one transaction per migration; return the names applied now."""
    done: list[str] = []
    for name, statements in migrations:
        if name in applied(conn):
            continue
        try:
            conn.execute("BEGIN")
            for statement in statements:
                conn.execute(statement)
            conn.execute("INSERT INTO schema_migrations (name) VALUES (?)", (name,))
            conn.commit()
        except sqlite3.Error:
            conn.rollback()
            raise
        done.append(name)
    return done


def pending(conn: sqlite3.Connection, migrations=MIGRATIONS) -> list[str]:
    done = applied(conn)
    return [name for name, _ in migrations if name not in done]


if __name__ == "__main__":
    connection = sqlite3.connect(sys.argv[1], isolation_level=None)
    try:
        ran = apply(connection)
        left = pending(connection)
        print(f"applied: {', '.join(ran) if ran else 'none'}")
        print(f"pending: {', '.join(left) if left else 'none'}")
    finally:
        connection.close()
```

Скрипт репетиции, `check_migrate.py`: сначала expand, вставка старой строки, бэкфилл, затем вторая миграция дважды — идемпотентность и ограничение.

```python
import sqlite3

import migrate

connection = sqlite3.connect(":memory:", isolation_level=None)
print(migrate.apply(connection, migrate.MIGRATIONS[:1]))  # ['0001_create_accounts']
connection.execute("INSERT INTO accounts (email, plan) VALUES ('ada@example.org', 'team')")
print(migrate.apply(connection))    # ['0002_add_display_name', '0003_plan_check']: backfill, then the contract step
print(migrate.apply(connection))    # [] on the second run: applied migrations are skipped
print(migrate.pending(connection))  # []
print(connection.execute("SELECT email, display_name, plan FROM accounts").fetchall())  # [('ada@example.org', 'ada', 'team')]
try:
    connection.execute("INSERT INTO accounts (email, plan) VALUES ('bad@example.org', 'platinum')")
except sqlite3.IntegrityError as error:
    print("check constraint:", error)
```

Чек-лист ревью перед производственным запуском:

```text
1. Is the migration append-only and one logical change?
2. Does the old app version still work after this migration (expand phase)?
3. Is the backfill batched, resumable, idempotent and throttled?
4. Are lock and statement timeouts set, and is the index built concurrently where required?
5. Has a failing statement been rehearsed on a copy, with a full rollback?
6. Is the destructive step in a separate deploy, after the old writes are gone?
7. Is there a backup, a restore drill and a forward-fix plan?
8. After deploy: versions, row counts, null counts and constraints verified?
```

## По шагам
1. Опишите целевую схему и правила данных; определите шаги expand, migrate и contract и то, какой деплой несёт каждый.
2. Создайте записи миграций с упорядоченными именами, одно логическое изменение на запись и без правок истории.
3. Добавьте таблицу версий и раннер; убедитесь, что каждая миграция идёт в своей транзакции, а сбой откатывается целиком.
4. Отрепетируйте на копии с производственными объёмами: два запуска на идемпотентность, затем внесите падающий оператор и проверьте откат.
5. Задеплойте expand-миграцию; выпустите код, пишущий обе формы, и оставьте старое чтение.
6. Запустите бэкфилл пакетами с журналом прогресса; проверьте число NULL и контрольные суммы данных до переключения чтения.
7. Выпустите contract-миграцию отдельным деплоем; сначала уберите старый код, затем удалите старый столбец или таблицу.
8. Проверьте в продакшене применённые версии, счётчики и ограничения и держите наготове исправление вперёд или восстановление.

## Валидация
- `python migrate.py app.db` печатает `applied: 0001_create_accounts, 0002_add_display_name, 0003_plan_check` и `pending: none`; второй запуск печатает `applied: none` и `pending: none`.
- `check_migrate.py` заполняет старую строку (`display_name` становится `ada`), применяет contract-шаг, отклоняет план `platinum` ограничением CHECK и завершается с кодом 0.
- Намеренно падающая миграция не оставляет частично созданных объектов: после ошибки остаются только ранее применённая таблица и `schema_migrations`, а сломанная миграция всё ещё в ожидании.
- Пример доказывает механику транзакций и раннера на SQLite; рекомендации по блокировкам, индексам и DDL для производственных баз им не проверяются и должны тестироваться на staging-копии.

## Решение проблем
- Миграция зависает на большой таблице: безграничный `UPDATE` или блокирующая сборка индекса держат блокировки; отмените, добавьте пакетность и стройте индексы конкурентно.
- Второй запуск падает: раннер не идемпотентен — проверьте, что применённые версии фиксируются до коммита и имя таблицы совпадает точно.
- Данные мигрированы наполовину после сбоя: базе с нетранзакционным DDL нужны мелкие шаги, контрольные точки и идемпотентные операторы; сверяйте счётчики перед продолжением.
- Старая версия приложения ломается после миграции: изменение не было обратно совместимым; перенесите разрушительную часть в более поздний деплой и держите старую форму, пока старая версия не уйдёт.
- Ограничение CHECK падает на contract-шаге: старые строки нарушают правило; очистите или изолируйте их на фазе migrate до ужесточения ограничения.
- Откат кажется невозможным после разрушительного изменения: поэтому это отдельный деплой с проверенной резервной копией; откатывайтесь вперёд новой миграцией и восстанавливайте только в крайнем случае.

## Первоисточники
- [Martin Fowler: Parallel Change (expand/contract)](https://martinfowler.com/bliki/ParallelChange.html) · [Refactoring databases](https://martinfowler.com/articles/evodb.html)
- [PostgreSQL: ALTER TABLE](https://www.postgresql.org/docs/current/sql-altertable.html) · [PostgreSQL: CREATE INDEX and CONCURRENTLY](https://www.postgresql.org/docs/current/sql-createindex.html) · [PostgreSQL: lock and statement timeouts](https://www.postgresql.org/docs/current/runtime-config-client.html#GUC-LOCK-TIMEOUT)
- [SQLite: ALTER TABLE](https://sqlite.org/lang_altertable.html) · [SQLite: transaction](https://sqlite.org/lang_transaction.html) · [MySQL: atomic DDL](https://dev.mysql.com/doc/refman/8.0/en/atomic-ddl.html)
- [Flyway documentation](https://documentation.red-gate.com/flyway) · [Python sqlite3 transaction control](https://docs.python.org/3/library/sqlite3.html#transaction-control)
