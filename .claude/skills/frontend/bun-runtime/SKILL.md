---
name: bun-runtime
description: "Run JavaScript/TypeScript with Bun: fast installs and builds, hot reload, built-in SQLite, fetch, and WebSocket. Use for all-in-one JS tooling."
category: frontend
tags: [bun, javascript, typescript, runtime, bundler]
models: [sonnet, opus, gpt-6, gemini-3, glm-5]
version: 1.1.0
created: 2026-05-14
updated: 2026-12-13
---
# Bun Runtime

Use Bun as a JavaScript/TypeScript runtime, package manager, bundler, or test runner. You can adopt these tools independently: installing dependencies with Bun does not require deploying the app on Bun.

## When to Use

- Use `bun run` for local scripts or services where the target runtime is verified. Keep Node.js for workloads depending on APIs or native addons your tests have not proved compatible.
- Use `bun test` for tests written against `bun:test`; verify migrated tests individually rather than assuming all Jest or Vitest behavior is identical.
- Use `bun:sqlite` for local SQLite access through Bun. Use a file-backed fixture and real deployment storage to test persistence or concurrency; `:memory:` proves neither.

## Quick Start

Install Bun using its official installation guide. Compare `bun --version` locally and in CI; this recipe used Bun 1.4.5. Use a maintained release with current fixes for real applications and pin that release per environment. Generate and commit `bun.lock` for a Bun-managed project; use `bun install --frozen-lockfile` in CI and do not delete the lockfile to resolve an installation failure.

## Step-by-Step

1. Record the current runtime, dependency policy, lockfile, and baseline test results before a migration.
2. Try the in-memory SQLite fixture first. If the application needs persistence, test a file-backed database on the actual target platform next.
3. Roll out one Bun responsibility at a time. A package-manager change can retain Node.js in production; changing the runtime calls for a separate integration check.

## Examples

Save as `todos.test.ts` in an empty directory. No package install is needed for the example. Strict mode supports named parameters without the prefix in the binding object; bind values instead of interpolating them.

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

## Validation

1. Run `bun test ./todos.test.ts`. The test checks a bound value with an apostrophe and a failed write against a database constraint.
2. For application code, run your project's type checker separately (e.g. `bun run typecheck` when the script exists). Executing TypeScript is not type checking.
3. For a Node-to-Bun migration, check dependency install policy and run the existing service’s integration tests with the real target runtime, including native addons and startup/shutdown. Measure install or startup performance on the same project and state whether caches were warm; do not assume a fixed speedup.

## Troubleshooting

- Missing packages after a frozen install: check the pinned version, lockfile and package manifest; check if a required dependency postinstall was allowed for that specific reviewed dependency.
- Runtime-specific imports fail on Node: `bun:sqlite` is a Bun built-in. Keep it behind a Bun-specific boundary or use a portable driver.
- Bundle starts locally but fails in release: confirm the bundle target and exercise the actual artifact on the intended runtime and platform.

## References

- [Install Bun](https://bun.com/docs/installation)
- [SQLite](https://bun.com/docs/runtime/sqlite)
- [Test runner](https://bun.com/docs/test)
- [Node.js compatibility](https://bun.com/docs/runtime/nodejs-compat)
- [Package installation](https://bun.com/docs/pm/cli/install)
