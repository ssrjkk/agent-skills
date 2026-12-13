---
name: graphql
description: "Design and implement GraphQL APIs: schemas, resolvers, queries, mutations, subscriptions, and N+1 avoidance. Use for flexible client-driven APIs."
category: backend
tags: [graphql, api, schema, resolvers, mutations, subscriptions, dataloader]
models: [sonnet, opus, gpt-6, gemini-3, glm-5]
version: 1.0.0
created: 2026-09-29
updated: 2026-09-29
author: ssrjkk
---
# GraphQL

> Validate schema, selection and nullable absence against a real JavaScript execution engine, without an HTTP server.

## Quick Start

Node.js 22+ and GraphQL.js 16. The sample does not require Apollo or a database.

```bash
npm init -y
npm install graphql@16
```

## When to Use

- Clients need explicitly selected fields from a typed graph.
- You can define stable schema contracts and model nullable fields intentionally.

## Best Practices

Validate queries before executing them; the graphql() helper does both. For batching, use a request-scoped loader with results ordered to match requested keys; avoid cross-user caching. Limit depth and cost on your deployment rather than assuming a resolver cache solves them.

## Dependencies

Node.js 22+ and GraphQL.js 16. The sample does not require Apollo or a database.

## Examples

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

## Step-by-Step

1. Save the executable example as app.mjs and the test as app.test.mjs.
2. Keep the SDL and resolver together until the contract is verified.
3. Add an HTTP adapter only after deciding status, context and transport policy.

## Validation

- Only title is returned for the selected book; a missing lookup returns null.
- A missing required variable fails input coercion; an unknown field fails document validation before resolver execution.
- No authentication, mutations, subscriptions or performance claims are tested.

## Troubleshooting

- If a field is unexpectedly null, inspect its resolver and the errors array.
- A required variable must be supplied under variables, not inserted into the query string.
- [GraphQL validation](https://graphql.org/learn/validation/) and [GraphQL.js API](https://www.graphql-js.org/api-v16/graphql/).
