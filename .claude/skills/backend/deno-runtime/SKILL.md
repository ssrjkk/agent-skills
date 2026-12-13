---
name: deno-runtime
description: "Build secure TypeScript apps with Deno: least-privilege permissions, web-standard APIs, zero-config tooling, and standalone binaries via deno compile. Use for server-side JS without Node."
category: backend
tags: [deno, runtime, typescript, javascript, secure]
models: [sonnet, opus, gpt-6, gemini-3, glm-5]
version: 1.0.0
created: 2026-05-14
updated: 2026-09-29
---
# Deno Runtime

> Use Web API request/response types and run a local HTTP test with only scoped network permissions.

## Quick Start

Install a supported Deno 2 release. This example has no third-party dependencies.

```bash
deno --version
```

## When to Use

- You want TypeScript tooling and standard Request/Response types without an external framework.
- You can write and maintain an explicit permission policy.

## Best Practices

Run only on loopback. The handler and test use no files, subprocesses or environment access at runtime. Dependency acquisition, module loading and runtime permission checks are separate concerns. If adding dependencies, pin reviewed versions and commit the lockfile.

## Dependencies

Install a supported Deno 2 release. This example has no third-party dependencies.

## Examples

```typescript
export function handle(request: Request): Response {
  const path = new URL(request.url).pathname;
  if (path !== "/health") {
    return Response.json({ error: "not_found" }, { status: 404 });
  }
  if (request.method !== "GET") {
    return Response.json({ error: "method_not_allowed" }, {
      status: 405,
      headers: { Allow: "GET" },
    });
  }
  return Response.json({ status: "ok" });
}

if (import.meta.main) {
  Deno.serve({ hostname: "127.0.0.1", port: 8000 }, handle);
}
```

```typescript
import { handle } from "./app.ts";

Deno.test("loopback HTTP contract", async () => {
  const server = Deno.serve({
    hostname: "127.0.0.1",
    port: 0,
    onListen() {},
  }, handle);
  try {
    const origin = `http://127.0.0.1:${server.addr.port}`;
    const response = await fetch(origin + "/health");
    if (response.status !== 200 || (await response.json()).status !== "ok") {
      throw new Error("expected healthy JSON");
    }
    const malformed = await fetch(origin + "/health", { method: "POST" });
    if (malformed.status !== 405 || malformed.headers.get("allow") !== "GET") {
      throw new Error("wrong method was not rejected");
    }
    await malformed.body?.cancel();
    const missing = await fetch(origin + "/missing");
    if (missing.status !== 404) throw new Error("expected not found");
    await missing.body?.cancel();
  } finally {
    await server.shutdown();
  }
});
```

```bash
deno check app.ts app_test.ts
deno test --no-prompt --allow-net=127.0.0.1 app_test.ts
# Optional manual check, in two terminals:
deno run --no-prompt --allow-net=127.0.0.1:8000 app.ts
curl -fsS http://127.0.0.1:8000/health
```

## Step-by-Step

1. Save the handler as app.ts and the test as app_test.ts.
2. Check the files and run the tests with scoped permissions.
3. Start the development server only when needed; stop it with Ctrl+C.

## Validation

- The real HTTP test returns 200 for GET /health, 405 with Allow for POST, and 404 for an unknown route.
- The test cleans up its listener. This is not a deployment, authentication or sandbox security audit.

## Troubleshooting

- If a permission is denied, identify the exact resource and scope; do not use --allow-all to make the example work.
- The smoke test chooses an ephemeral port; if port 8000 is busy, use the test or change the manual server port.
- [Deno permissions](https://docs.deno.com/runtime/fundamentals/security/) and [Deno.serve](https://docs.deno.com/api/deno/~/Deno.serve).
