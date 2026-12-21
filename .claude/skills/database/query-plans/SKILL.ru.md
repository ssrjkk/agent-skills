---
name: query-plans
description: "Читайте планы запросов и чините медленные запросы: полные сканы, отсутствующие и покрывающие индексы, не sargable-предикаты, сортировки, keyset-пагинация и N+1 — с проверкой на SQLite."
category: database
tags: [database, sql, query-plan, indexes, performance, sqlite, explain, audit]
models: [sonnet, opus, gpt-6, gemini-3, glm-5]
version: 1.0.0
created: 2026-12-21
updated: 2026-12-21
language: ru
original: query-plans
author: ssrjkk
---

# Планы запросов

> Запрос быстр настолько, насколько быстр его план. Сначала прочитайте план, потом добавьте индекс, который план просит, — а не индекс, который вы угадали.

## Быстрый старт
1. Прогоните запрос под `EXPLAIN QUERY PLAN` (SQLite), `EXPLAIN (ANALYZE, BUFFERS)` (PostgreSQL) или `EXPLAIN` (MySQL) на данных, похожих на продакшен.
2. Ищите `SCAN`, `USE TEMP B-TREE FOR ORDER BY`, большие оценки строк и вложенные циклы; выпишите индекс, который превращает скан в `SEARCH … USING INDEX`.
3. Закрепите новый план тестом (`index_used(...)`), чтобы удалённый или сломанный индекс валил CI, а не продакшен.

## Когда использовать
- Когда список, отчёт, поиск или дашборд замедляется по мере роста таблицы.
- Когда добавляете индекс, меняете составной индекс или переписываете `WHERE` / `ORDER BY`.
- Когда пагинация использует большой `OFFSET`, а страница выполняет один и тот же запрос на каждую строку (N+1).
- Для изменения схемы с безопасным добавлением индексов смотрите `database/schema-migrations`; для деталей конкретных СУБД — `database/postgresql`, `database/mysql` или `database/sqlite`.

## Лучшие практики
- **Читайте план, а не секундомер.** Один быстрый прогон на прогретом кэше скрывает скан; запускайте `EXPLAIN` на реалистичном числе строк и смотрите, что движок собирается делать. Время замеряйте отдельно от плана.
- **Знайте узлы.** `SCAN table` — полный скан таблицы; `SEARCH table USING INDEX` — поиск по индексу плюс чтение таблицы; `SEARCH table USING COVERING INDEX` — ответ только из индекса; `SCAN table USING COVERING INDEX` — полный скан индекса, он всё равно читает каждую запись. `USE TEMP B-TREE FOR ORDER BY` или `GROUP BY` значит, что сортировка не уложилась в индекс.
- **Стройте составной индекс слева направо.** Сначала столбцы равенства, затем диапазон или сортировка: `(tenant_id, kind, created_at)` обслуживает `WHERE tenant_id = ? AND kind = ? ORDER BY created_at DESC` и для фильтра, и для порядка.
- **Держите предикаты sargable.** Голый столбец слева: `created_at >= ? AND created_at < ?` вместо `date(created_at) = ?`; `substr(kind, 1, 3) = 'log'` не может искать по индексу на `kind`. Перепишите предикат или создайте индекс по выражению, точно совпадающий с ним; следите за неявными приведениями между текстовыми и целочисленными столбцами.
- **Покрывайте горячее чтение.** Выбирайте только нужные столбцы и позволяйте индексу их покрыть (все столбцы в индексе или `INCLUDE` в PostgreSQL): план покажет `USING COVERING INDEX` и пропустит чтение таблицы.
- **Индексируйте по селективности, а не по симметрии.** Индекс по одному низкоселективному столбцу редко помогает; используйте составной индекс или частичный индекс для горячего подмножества (`CREATE INDEX ... ON events (created_at) WHERE kind = 'purchase'`).
- **Один индекс на путь доступа.** Каждый индекс стоит записи, места и vacuum; удаляйте неиспользуемые индексы и проверяйте, что два индекса не дублируют префикс друг друга.
- **Пагинация по ключу, а не по offset.** `WHERE (created_at, id) < (?, ?) ORDER BY created_at DESC, id DESC LIMIT 20` использует индекс; `OFFSET 10000` читает и выбрасывает десять тысяч строк.
- **Убивайте N+1 рано.** Один и тот же запрос на каждую строку в цикле — проблема плана на уровне приложения: берите данные через `JOIN`, пакеты `IN` или загрузчик на запрос; считайте число запросов на запрос пользователя как проверку в тесте.
- **Обновляйте статистику и перепроверяйте после обновлений.** Запускайте `ANALYZE` (SQLite), держите autovacuum и статистику здоровыми в PostgreSQL и перезапускайте тесты планов после обновления движка; планы меняются у вас под ногами.

## Зависимости
Python 3.10+ и стандартная библиотека `sqlite3` для запускаемого примера. Тот же метод чтения применим к PostgreSQL и MySQL с их вариантами `EXPLAIN`.

## Примеры

Скрипт `plan_audit.py`: создаёт 5 000 строк событий, сравнивает план до и после одного составного индекса и показывает, почему обёрнутый предикат всё ещё сканирует.

```python
import sqlite3

ROWS = 5000
QUERY = """
SELECT id, created_at FROM events
WHERE tenant_id = ? AND kind = ?
ORDER BY created_at DESC
LIMIT 20
"""


def seed(conn: sqlite3.Connection, rows: int = ROWS) -> None:
    conn.execute(
        "CREATE TABLE events (id INTEGER PRIMARY KEY, tenant_id INTEGER NOT NULL, kind TEXT NOT NULL, "
        "created_at TEXT NOT NULL, payload TEXT NOT NULL DEFAULT '')"
    )
    conn.executemany(
        "INSERT INTO events (tenant_id, kind, created_at) VALUES (?, ?, ?)",
        ((i % 50, ("login", "export", "purchase")[i % 3], f"2026-12-{1 + i % 28:02d}T{i % 24:02d}:00:00Z") for i in range(rows)),
    )


def plan(conn: sqlite3.Connection, sql: str, params: tuple = ()) -> list[str]:
    return [row[3] for row in conn.execute("EXPLAIN QUERY PLAN " + sql, params)]


def index_used(steps: list[str]) -> bool:
    """True only for an index seek; a full table scan or a full index scan does not count."""
    return any("SEARCH" in step and ("USING INDEX" in step or "USING COVERING INDEX" in step) for step in steps)


if __name__ == "__main__":
    conn = sqlite3.connect(":memory:")
    seed(conn)
    sample = (7, "login")
    before = plan(conn, QUERY, sample)
    print("before:", " | ".join(before), "| index used:", index_used(before))
    conn.execute("CREATE INDEX idx_events_tenant_kind_created ON events (tenant_id, kind, created_at)")
    after = plan(conn, QUERY, sample)
    print("after: ", " | ".join(after), "| index used:", index_used(after))
    wrapped = plan(conn, "SELECT id FROM events WHERE substr(kind, 1, 3) = 'log'")
    print("wrapped predicate:", " | ".join(wrapped), "| index used:", index_used(wrapped))
    ranged = plan(conn, "SELECT id FROM events WHERE tenant_id = ? AND created_at >= ? AND created_at < ?", (7, "2026-12-20", "2026-12-21"))
    print("range predicate:  ", " | ".join(ranged), "| index used:", index_used(ranged))
```

Что он печатает: скан и временная сортировка исчезают после одного составного индекса, а `substr(kind, …)` оставляет полный скан индекса:

```text
before: SCAN events | USE TEMP B-TREE FOR ORDER BY | index used: False
after:  SEARCH events USING COVERING INDEX idx_events_tenant_kind_created (tenant_id=? AND kind=?) | index used: True
wrapped predicate: SCAN events USING COVERING INDEX idx_events_tenant_kind_created | index used: False
range predicate:   SEARCH events USING COVERING INDEX idx_events_tenant_kind_created (tenant_id=?) | index used: True
```

Как читать узлы, которые встретятся:

```text
SQLite EXPLAIN QUERY PLAN          meaning                                    action
SCAN table                         full table scan                            index a selective predicate or accept it for small tables
SEARCH table USING INDEX           index seek, then table lookup              good; check the index matches the predicate
SEARCH table USING COVERING INDEX  seek answered from the index alone         best for hot read paths: no table lookup
SCAN table USING COVERING INDEX    full index scan                            usually still wrong: predicate not sargable or not selective
USE TEMP B-TREE FOR ORDER BY       sort after reading rows                    index equality columns first, then the sort column
PostgreSQL Seq Scan                full scan                                  check rows removed by filter and table size
PostgreSQL Index Scan / Bitmap     index access                               compare estimated rows with actual rows (ANALYZE, BUFFERS)
MySQL type ALL / index / range / ref                                          aim for const, eq_ref, ref, range; rows shows the estimate
```

Правила проектирования индексов за примером:

```text
1. Equality columns first, then range or sort columns: (tenant_id, kind, created_at) serves WHERE tenant_id = ? AND kind = ? ORDER BY created_at DESC.
2. Keep predicates on the bare column: created_at >= ? AND created_at < ? instead of date(created_at) = ?; substr(kind, 1, 3) defeats the index.
3. Cover hot reads: include every selected column in the index (INCLUDE in PostgreSQL) so the plan says COVERING INDEX.
4. Prefer partial indexes for a hot subset: CREATE INDEX ... ON events (created_at) WHERE kind = 'purchase'.
5. One index per access path, not per column: each index costs writes and storage; drop unused ones.
6. Page with keyset (created_at, id) < (?, ?) instead of OFFSET; OFFSET still reads and discards rows.
7. Assert the plan in tests: index_used(plan(...)) must stay True so a dropped index fails CI.
```

## По шагам
1. Снимите медленный запрос с реальными параметрами и размерами таблиц; запустите `EXPLAIN` вашего движка на данных, похожих на продакшен.
2. Читайте план с самого внутреннего узла: найдите каждый `SCAN`, временную сортировку или большую оценку строк и отметьте, из какого предиката или сортировки он берётся.
3. Перепишите не-sargable предикаты (функции или приведения над столбцом) в диапазонные условия по голому столбцу.
4. Добавьте один составной индекс: сначала столбцы равенства, затем диапазон или сортировку; выбирайте только столбцы, которые индекс может покрыть.
5. Перезапустите `EXPLAIN`: ожидаемый узел — `SEARCH … USING [COVERING] INDEX` и без `USE TEMP B-TREE FOR ORDER BY` для запроса-списка.
6. Замерьте время до и после на одном наборе данных и проверьте, что задержка записи и размер индекса приемлемы.
7. Добавьте проверку плана в набор тестов и просмотрите другие запросы к этой таблице на тот же недостающий индекс.

## Валидация
- `python plan_audit.py` печатает строку `before` со `SCAN events` и `USE TEMP B-TREE FOR ORDER BY` (`index used: False`), строку `after` с `USING COVERING INDEX` (`index used: True`), обёрнутый предикат `substr`, который всё ещё не поиск по индексу (`False`), и диапазонный предикат, использующий индекс (`True`).
- `index_used` возвращает `False` для полного скана таблицы и для `SCAN … USING COVERING INDEX` (полный скан индекса) и `True` только для `SEARCH … USING INDEX` или `USING COVERING INDEX`.
- Пример с планом выполняется в памяти на 5 000 строках и доказывает форму плана, а не задержку; продакшен-проверка сравнивает время и чтение буферов на реальных объёмах.
- Проверка плана в наборе тестов падает, если составной индекс удалён или изменён порядок его столбцов.

## Решение проблем
- План всё ещё говорит `SCAN` после добавления индекса: предикат использует функцию, другой порядок столбцов или неявное приведение, либо оптимизатор считает фильтр недостаточно селективным; перепишите предикат или подгоните индекс так, чтобы столбцы равенства шли первыми.
- `USE TEMP B-TREE FOR ORDER BY` остаётся: ведущие столбцы индекса не совпадают с равенствами плюс направлением сортировки, либо запрос сортирует по выражению или другому столбцу.
- PostgreSQL показывает индексный скан, но оценка строк сильно расходится с реальной: выполните `ANALYZE`, проверьте коррелированные столбцы и рассмотрите расширенную статистику.
- Запрос быстрый в тестах и медленный в продакшене: тестовые таблицы крошечные; засейте реалистичные объёмы, выполните `ANALYZE` и перепроверьте план.
- `SELECT *` мешает покрывающему индексу: перечислите столбцы, которые реально нужны вызывающему коду; меньше столбцов — больше возможностей покрытия и меньше payload.
- Пагинация замедляется на поздних страницах: замените `OFFSET` на keyset-пагинацию по `(created_at, id)` и добавьте столбец-тайбрейкер, чтобы строки не пропускались и не повторялись.
- Задержка записи выросла после добавления индексов: удалите неиспользуемые или дублирующиеся индексы; каждый индекс платит на вставке, обновлении и удалении.

## Первоисточники
- [SQLite: EXPLAIN QUERY PLAN](https://sqlite.org/eqp.html) · [SQLite: query optimizer overview](https://www.sqlite.org/optoverview.html) · [SQLite: CREATE INDEX](https://www.sqlite.org/lang_createindex.html) · [SQLite: EXPLAIN](https://www.sqlite.org/lang_explain.html)
- [PostgreSQL: using EXPLAIN](https://www.postgresql.org/docs/current/using-explain.html) · [PostgreSQL: indexes](https://www.postgresql.org/docs/current/indexes.html) · [MySQL: EXPLAIN output](https://dev.mysql.com/doc/refman/8.0/en/explain.html)
- [Use The Index, Luke: SQL indexing and query performance](https://use-the-index-luke.com/)
