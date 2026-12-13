---
name: graphql
description: "Design and implement GraphQL APIs: schemas, resolvers, queries, mutations, subscriptions, and N+1 avoidance. Use for flexible client-driven APIs."
category: backend
tags: [graphql, backend, russian]
models: [sonnet, opus]
version: "1.0"
language: ru
original: graphql
author: ssrjkk
---
# GraphQL

> Проверьте схему, выбор полей и отсутствие объекта на настоящем движке GraphQL, без HTTP-сервера.

## Быстрый старт

Node.js 22+ и GraphQL.js 16. Apollo и база данных для примера не нужны.

```bash
npm init -y
npm install graphql@16
```

## Когда использовать

- Клиентам нужен выбор полей из типизированного графа.
- Можно сформулировать стабильный контракт схемы и осознанно задать nullable поля.

## Лучшие практики

Проверяйте операции до выполнения: graphql() объединяет оба этапа. Для группировки используйте загрузчик на один запрос и выдавайте результаты в порядке ключей; не кешируйте данные между пользователями. Ограничения глубины и стоимости относятся к деплою, их не заменяет кеш резолверов.

## Зависимости

Node.js 22+ и GraphQL.js 16. Apollo и база данных для примера не нужны.

## Примеры

```graphql
type Book { id: ID!, title: String! }
type Query { book(id: ID!): Book }
```

```javascript
import { buildSchema, graphql } from "graphql";

const schema = buildSchema(`
  type Book { id: ID!, title: String! }
  type Query { book(id: ID!): Book }
`);

const books = new Map([["b1", { id: "b1", title: "A local fixture" }]]);
const rootValue = { book: ({ id }) => books.get(id) ?? null };

export function execute(source, variableValues) {
  return graphql({ schema, source, variableValues, rootValue });
}
```

```javascript
import assert from "node:assert/strict";
import { test } from "node:test";
import { execute } from "./app.mjs";

test("selects exactly the requested field, reports absence and rejects invalid input", async () => {
  const query = "query ($id: ID!) { book(id: $id) { title } }";
  const found = await execute(query, { id: "b1" });
  assert.equal(found.errors, undefined);
  assert.equal(found.data.book.title, "A local fixture");
  assert.deepEqual(Object.keys(found.data.book), ["title"]);
  assert.equal((await execute(query, { id: "missing" })).data.book, null);
  assert.equal((await execute(query, {})).errors?.length, 1);
  const invalid = await execute('{ book(id: "b1") { unknownField } }');
  assert.equal(invalid.errors?.length, 1);
  assert.equal(invalid.data, undefined);
});
```

```bash
node --test app.test.mjs
```

## Пошаговый процесс

1. Сохраните исполняемый код в app.mjs, тест в app.test.mjs.
2. До проверки контракта держите SDL и резолвер рядом.
3. Подключайте HTTP-слой после выбора правил транспорта, статусов и контекста.

## Валидация

- Для выбранной книги возвращается только title; отсутствующая книга даёт null.
- Отсутствующая обязательная переменная даёт ошибку приведения входа; неизвестное поле отклоняется при проверке документа, до выполнения резолверов.
- Аутентификация, мутации, подписки и производительность не проверяются.

## Решение проблем

- Если поле неожиданно равно null, проверьте резолвер и массив errors.
- Обязательные переменные передавайте отдельно, а не вставляйте в строку запроса.
- [Проверка операций](https://graphql.org/learn/validation/) и [API GraphQL.js](https://www.graphql-js.org/api-v16/graphql/).
