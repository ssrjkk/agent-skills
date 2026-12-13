---
name: express
description: 'Build tested Express 5 HTTP endpoints with explicit validation, routing, and local JSON contract tests. Use for Node.js backend APIs.'
category: backend
tags: [express, backend, russian]
models: [sonnet, opus]
version: 1.1
language: ru
original: express
author: ssrjkk
---
# Express 5

> Соберите небольшой HTTP API с воспроизводимым контрактом без продакшен-инфраструктуры.

## Быстрый старт
Работайте в новом локальном каталоге. Установите только нужный фреймворк и сохраните блок приложения и блок тестов из примера в два файла. Пример считает цену от 1 до 10 товаров по 200 копеек и ничего не записывает.

```bash
npm init -y
npm install express@5
```

## Когда использовать
- Сделать предсказуемый JSON-эндпоинт и проверить границу приёма внешнего ввода.
- Обернуть бизнес-правило простым HTTP-слоем до добавления БД, воркеров и API-фреймворка.
- Зафиксировать контракт тестами неверного ввода, метода и отсутствующего маршрута.
- Добавляйте аутентификацию и хранение по задаче: в примере только чтение.

## Лучшие практики

### Граница HTTP
- Явно задайте допустимый ввод. Отклоняйте пропуски, повторы, дроби и выход за пределы вместо неявного преобразования.
- Для денег используйте целые минимальные единицы и опишите их в JSON.
- Различайте ошибки валидации, метода и маршрута. Разрешите HEAD там, где безопасен GET; операции записи не должны быть GET.
- Когда пример растёт, отделяйте бизнес-правило от HTTP-интеграции.

### Безопасность продакшена
- В Express 5 отклонённый Promise из async-маршрута передаётся обработчику ошибок. Ставьте его после маршрутов и не отдавайте стеки или приватные поля запроса.
- Валидируйте и ограничивайте ввод на границе. Аутентификация и авторизация проверяются отдельно.
- Фиксируйте версию зависимости и проверяйте обновления. Не переносите конфигурацию примера или dev-сервер в продакшен.
- До публикации проверьте конфигурацию, отсутствие секретов в логах и работу за реальным прокси.

## Зависимости
Node.js 22+ или более новая поддерживаемая LTS с fetch и Express 5. Тесты открывают временный порт только на 127.0.0.1 и закрывают сервер.

```bash
node --version
npm ls express
```

## Примеры
Сохраните приложение как `quote.mjs`, тесты как `quote.test.mjs`. Блоки полные; им не нужна внешняя база или публичный эндпоинт.

```javascript
import express from "express";

const accepted = new Set(Array.from({ length: 10 }, (_, i) => String(i + 1)));

export function createApp() {
  const app = express();
  app.disable("x-powered-by");

  app.get("/api/quote/", (req, res) => {
    const quantity = req.query.quantity;
    if (typeof quantity !== "string" || !accepted.has(quantity)) {
      return res.status(400).json({ error: "invalid_quantity" });
    }
    const n = Number(quantity);
    return res.json({ quantity: n, total_cents: n * 200 });
  });

  app.all("/api/quote/", (_req, res) => {
    res.set("Allow", "GET, HEAD").status(405).json({ error: "method_not_allowed" });
  });

  app.use((_req, res) => res.status(404).json({ error: "not_found" }));
  return app;
}
```

```javascript
import assert from "node:assert/strict";
import { once } from "node:events";
import { after, before, test } from "node:test";
import { createApp } from "./quote.mjs";

let server;
let origin;
before(async () => {
  server = createApp().listen(0, "127.0.0.1");
  await once(server, "listening");
  origin = `http://127.0.0.1:${server.address().port}`;
});
after(async () => {
  if (server) await new Promise((resolve, reject) => server.close(
    error => error ? reject(error) : resolve(),
  ));
});

test("boundaries", async () => {
  for (const n of [1, 10]) {
    const r = await fetch(`${origin}/api/quote/?quantity=${n}`);
    assert.equal(r.status, 200);
    assert.deepEqual(await r.json(), { quantity: n, total_cents: n * 200 });
  }
});

test("bad input", async () => {
  for (const query of ["", "?quantity=0", "?quantity=11", "?quantity=2.5",
                       "?quantity=2&quantity=3", "?quantity=2%0A"]) {
    const r = await fetch(origin + "/api/quote/" + query);
    assert.equal(r.status, 400);
    assert.deepEqual(await r.json(), { error: "invalid_quantity" });
  }
});

test("method and route", async () => {
  const url = origin + "/api/quote/?quantity=2";
  const head = await fetch(url, { method: "HEAD" });
  assert.equal(head.status, 200);
  assert.equal(await head.text(), "");
  const post = await fetch(url, { method: "POST" });
  assert.equal(post.status, 405);
  assert.equal(post.headers.get("allow"), "GET, HEAD");
  assert.equal((await fetch(origin + "/not-found/")).status, 404);
});
```

```bash
node --test quote.test.mjs
```

Ожидается: значения 1 и 10 проходят, пропуск, повтор или неверный формат дают 400, POST возвращает 405, неизвестный маршрут — 404. Проверяется HTTP-контракт, а не аутентификация, миграции или доступность продакшена.

## Пошаговый процесс
1. Запишите допустимый ввод и коды ответа.
2. Сделайте обработчик с явными ответами успеха и валидации.
3. Добавьте тесты обеих границ, неверного ввода, метода и маршрута.
4. Запустите их в чистом окружении и проверьте JSON и коды.
5. Отдельно добавьте хранение и доступ, если они нужны, с тестами соответствующих границ.
6. Перед публикацией проверьте службу через её реальную входную точку.

## Валидация
- JSON использует согласованные поля и копейки; отказ ввода не скрыт.
- Для проверки отказов не нужны сетевые секреты и общая инфраструктура.
- HEAD не возвращает тело, POST не запускает обработчик чтения.
- Это детерминированный локальный тест, не оценка производительности и не сертификация безопасности.

## Решение проблем
- 404 на известном маршруте: проверьте путь и правило завершающего слеша.
- Неожиданный 400: посмотрите форму входа, включая повторённые ключи.
- При проблеме зависимости сначала проверьте документированную версию фреймворка и рантайма.
- [Express 5 API](https://expressjs.com/en/5x/api.html), [обработка ошибок](https://expressjs.com/en/guide/error-handling.html), [миграция на Express 5](https://expressjs.com/en/guide/migrating-5.html).
