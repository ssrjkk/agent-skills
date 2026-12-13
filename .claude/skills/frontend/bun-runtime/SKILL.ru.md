---
name: bun-runtime
description: "Run JavaScript/TypeScript with Bun: fast installs and builds, hot reload, built-in SQLite, fetch, and WebSocket. Use for all-in-one JS tooling."
category: frontend
tags: [bun-runtime, frontend, russian]
models: [sonnet, opus]
version: "1.1.0"
language: ru
original: bun-runtime
---
# Bun Runtime

Используйте Bun как среду исполнения JavaScript/TypeScript, пакетный менеджер, сборщик или раннер тестов. Эти инструменты независимы: установка зависимостей через Bun не требует запуска приложения на Bun.

## Когда использовать

- Используйте `bun run` для скриптов и сервисов, проверенных на целевой среде. Оставьте Node.js для кода, совместимость API или нативных модулей которого ещё не подтверждена тестами.
- Для тестов с `bun:test` используйте `bun test`; при миграции проверяйте поведение тестов, а не рассчитывайте на полную замену Jest или Vitest.
- Используйте `bun:sqlite` для локальной SQLite. Тестируйте сохранность данных и конкурентный доступ отдельно на файловой БД и целевом хранилище: `:memory:` этого не проверяет.

## Быстрый старт

Установите Bun по официальной инструкции. Сверьте `bun --version` локально и в CI; пример проверен на Bun 1.4.5. Для реальных приложений выбирайте поддерживаемый выпуск с актуальными исправлениями и фиксируйте его версию. Сгенерируйте и закоммитьте `bun.lock` при использовании Bun как пакетного менеджера. В CI запускайте `bun install --frozen-lockfile` и не удаляйте lockfile в ответ на ошибку установки.

## Порядок работы

1. Перед миграцией зафиксируйте исходный рантайм, правила установки зависимостей, lockfile и результаты тестов.
2. Начните с примера SQLite в памяти. Если приложению нужно сохранять данные, затем протестируйте файловую БД на реальной целевой платформе.
3. Внедряйте инструменты Bun по одному. После замены пакетного менеджера в продакшене можно оставить Node.js; замена рантайма требует отдельной интеграционной проверки.

## Примеры

Сохраните код как `todos.test.ts` в пустой папке. Дополнительные пакеты не нужны. В строгом режиме именованные параметры передаются в объекте без префикса; передавайте значения отдельно от SQL.

```typescript
// todos.test.ts
import { Database } from "bun:sqlite";
import { expect, test } from "bun:test";

test("stores a literal title and rejects an empty one", () => {
  const db = new Database(":memory:", { strict: true });
  try {
    db.run("CREATE TABLE todos (title TEXT NOT NULL CHECK (length(title) > 0))");
    const insert = db.query("INSERT INTO todos (title) VALUES ($title)");
    const title = "Ada's first task";
    insert.run({ title });
    expect(() => insert.run({ title: "" })).toThrow();
    expect(db.query("SELECT title FROM todos").all()).toEqual([{ title }]);
  } finally {
    db.close();
  }
});
```

```bash
bun --version
bun test ./todos.test.ts
```

## Проверка

1. Запустите `bun test ./todos.test.ts`. Тест проверяет запись значения с апострофом через параметр и отказ при нарушении ограничения БД.
2. Отдельно запустите проверку типов проекта, например `bun run typecheck`, если такой скрипт есть. Выполнение TypeScript не заменяет проверку типов.
3. При переходе с Node на Bun проверьте правила установки зависимостей, запустите интеграционные тесты сервиса на реальном целевом рантайме и проверьте нативные модули, запуск и остановку. Измеряйте время установки или старта на одном проекте, отмечая состояние кеша; не обещайте фиксированный прирост скорости.

## Диагностика

- После замороженной установки не хватает пакета: сверьте версию, lockfile и манифест. Если зависимости нужен postinstall, проверьте разрешение именно этой проверенной зависимости.
- Импорт не работает в Node: `bun:sqlite` встроен в Bun. Изолируйте его в Bun-специфичном модуле или используйте переносимый драйвер.
- Сборка запускается локально, но падает в релизе: проверьте цель сборки и протестируйте сам артефакт на целевой платформе и рантайме.

## Источники

- [Установка Bun](https://bun.com/docs/installation)
- [SQLite](https://bun.com/docs/runtime/sqlite)
- [Раннер тестов](https://bun.com/docs/test)
- [Совместимость с Node.js](https://bun.com/docs/runtime/nodejs-compat)
- [Установка пакетов](https://bun.com/docs/pm/cli/install)
