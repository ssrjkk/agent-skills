---
name: prisma-orm
description: "Use Prisma ORM when the generated client, typed queries and migration history fit a TypeScript app. Keep parameterized SQL available for operations the ORM cannot express efficiently."
category: database
tags: [prisma, orm, database, typescript, postgresql]
models: [sonnet, opus, gpt-6, gemini-3, glm-5]
created: 2026-05-14
version: 1.1.0
updated: 2026-12-13
---
# Prisma ORM

## Quick Start

This SQLite exercise pins Prisma **7.10.1** with Node.js **24 LTS**; it does not assume the next major has the same API. Run in a fresh directory or the provided examples directory. It writes only the local `skill.db` and generated files.

```bash
cd examples
npm install
npm run check
```

## When to Use

Use Prisma ORM when the generated client, typed queries and migration history fit a TypeScript app. Keep parameterized SQL available for operations the ORM cannot express efficiently.

## Step-by-Step

1. Keep the CLI, generated client dependency and adapter on matching versions. Prisma 7 uses a configured connection URL, an explicit generated client path and a driver adapter for this setup.

2. Commit reviewed SQL migrations alongside schema changes. Use `migrate dev` on disposable development databases and `migrate deploy` for reviewed migrations in delivery; generate the client explicitly and separately.

3. Use `select` to restrict response shape, bound pages with a stable sort, and profile generated queries before changing the relation strategy. Index foreign keys used by hot predicates; the engine does not always create them for you.

4. Use nested writes for dependent relation writes. Keep interactive transactions short; make retries bounded and idempotent where conflicts are expected.

5. Avoid untrusted string concatenation in raw SQL, and configure a least-privilege runtime identity separately from migration credentials outside SQLite.

## Examples

[Runnable fixture](./examples/exercise.ts)

```bash
# From the example directory; npm run check includes both steps.
npm exec prisma migrate deploy
npm exec prisma generate
```

## Validation

The exercise validates the schema, deploys its initial migration, generates a client, type-checks and asserts nested write output and rollback. A repeat run must succeed without reapplying the migration.

Verified twice on Node.js 24.24.0 and Prisma 7.10.1: initial migration followed by no pending migrations, with the same rollback assertion both times.

## Troubleshooting

SQLite success is not PostgreSQL/MySQL compatibility proof. Exercise your target provider, connection pooling, concurrent writes and migration locks before release.

## Sources

- [SQLite quickstart](https://www.prisma.io/docs/orm/quickstart/sqlite)
- [Prisma 7 upgrade guide](https://www.prisma.io/docs/orm/more/upgrade-guides/upgrading-versions/upgrading-to-prisma-7)
- [Release status](https://www.prisma.io/docs/orm/release-status)
- [Migrate deploy](https://www.prisma.io/docs/orm/reference/prisma-cli-reference#migrate-deploy)
