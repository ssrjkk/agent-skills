---
name: express
description: 'Build tested Express 5 HTTP endpoints with explicit validation, routing, and local JSON contract tests. Use for Node.js backend APIs.'
category: backend
tags: [express, nodejs, javascript, typescript, middleware, api, backend]
models: [sonnet, opus, gpt-6, gemini-3, glm-5]
version: 1.1.0
created: 2026-09-26
updated: 2026-12-13
author: ssrjkk
---
# Express 5

> Build one small HTTP API with a contract that can be replayed without production infrastructure.

## Quick Start
Use a new local directory. Install only the framework needed for the sample, then save the application and test blocks below as two files. The sample handles a quote for 1 through 10 items at 200 cents each and performs no write.

```bash
npm init -y
npm install express@5
```

## When to Use
- Build a predictable JSON endpoint and verify the boundary at which external input is accepted.
- Use one small adapter around business rules before adding a database, workers or an API framework.
- Protect a contract with tests for invalid input, wrong methods and unknown routes.
- Use authentication and persist data only when the task requires it; neither is implemented in this read-only example.

## Best Practices

### HTTP boundary
- Keep one explicit rule for allowed inputs. Reject missing, repeated, decimal and out-of-range values instead of relying on numeric coercion.
- Use integer minor units for currency and document their meaning in the JSON response.
- Distinguish validation errors from method and route errors. Allow HEAD where GET is safe; do not expose a mutation as GET.
- Keep framework integration separate from the pure business rule when the example grows.

### Production safety
- In Express 5, rejected promises from an async route propagate to error middleware. Put error middleware after routes and avoid exposing stack traces or private request fields.
- Validate and limit inputs at the boundary. Authentication and authorization are separate from validation.
- Use a fixed production dependency version with updates reviewed. Do not use a development listener or example configuration as the production deployment recipe.
- Test deployment configuration, request logging without secrets, and behavior behind the actual proxy before exposing a service.

## Dependencies
Node.js 22+ or a supported newer LTS with native fetch, and Express 5. Tests bind to an ephemeral 127.0.0.1 port and close the server.

```bash
node --version
npm ls express
```

## Examples
Save the application block as `quote.mjs` and the test block as `quote.test.mjs`. Both are complete and share no external database or public endpoint.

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

Expected: 1 and 10 succeed; missing, repeated or malformed quantities return 400; a POST returns 405; an unknown route returns 404. The sample covers the HTTP contract, not authentication, database migration or production uptime.

## Step-by-Step
1. State the allowed inputs and expected status codes.
2. Write an endpoint with an explicit success and validation response.
3. Write tests for both boundaries, bad inputs, wrong methods and routing.
4. Run the tests in a clean environment and verify JSON and status codes.
5. Add storage and access decisions separately, with tests for those boundaries.
6. Observe the actual service through its deployment entry point before real use.

## Validation
- JSON uses the declared names and cents; input rejection is explicit.
- Failure examples do not need network credentials or a shared service.
- HEAD is bodyless, and POST cannot accidentally run the read-only route.
- Treat this as one deterministic local test, not a performance or security certification.

## Troubleshooting
- A 404 with a known route: check the path and the slash policy.
- A surprising 400: inspect the received shape, including repeated query keys.
- Check the documented framework version and matching runtime before debugging a dependency issue.
- [Express 5 API](https://expressjs.com/en/5x/api.html), [error handling](https://expressjs.com/en/guide/error-handling.html), [Express 5 migration guide](https://expressjs.com/en/guide/migrating-5.html).
