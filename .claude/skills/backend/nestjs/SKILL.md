---
name: nestjs
description: "Build Node.js server-side applications with NestJS: modules, dependency injection, decorators, and API layers."
category: backend
tags: [nestjs, nodejs, typescript, api, decorators]
models: [sonnet, opus, gpt-6, gemini-3, glm-5]
version: 1.0.0
created: 2026-05-14
updated: 2026-09-29
---
# NestJS

> Start a small NestJS 11 application and test runtime DTO validation through real loopback HTTP.

## Quick Start

Use Node.js 22+ and a new directory. This exercise uses the maintained NestJS 11 API with TypeScript legacy decorator metadata; for other majors consult the official migration guide.

```bash
npm init -y
npm install @nestjs/common@11 @nestjs/core@11 @nestjs/platform-express@11 reflect-metadata rxjs class-validator class-transformer
npm install -D typescript@5.9 @types/node@22
```

## When to Use

- The backend benefits from explicit modules, injectable services and HTTP controllers.
- Runtime validation can be enforced at the controller boundary.

## Best Practices

Keep controller parameters simple and use a concrete class for DTOs: a TypeScript interface is erased at runtime. Use validation explicitly for request parsing, and use guards for authorization rather than confusing validation with access control. This app uses no persistence.

## Dependencies

Use Node.js 22+ and a new directory. This exercise uses the maintained NestJS 11 API with TypeScript legacy decorator metadata; for other majors consult the official migration guide.

## Examples

```typescript
import "reflect-metadata";
import { Body, Controller, Injectable, Module, Post, ValidationPipe } from "@nestjs/common";
import { NestFactory } from "@nestjs/core";
import { IsString, Length } from "class-validator";

class CreateNoteDto {
  @IsString()
  @Length(1, 80)
  text!: string;
}

@Injectable()
class NotesService {
  create(text: string) {
    return { text };
  }
}

@Controller("notes")
class NotesController {
  constructor(private readonly notes: NotesService) {}

  @Post()
  create(@Body() body: CreateNoteDto) {
    return this.notes.create(body.text);
  }
}

@Module({ controllers: [NotesController], providers: [NotesService] })
class AppModule {}

export async function start() {
  const app = await NestFactory.create(AppModule, { logger: false });
  app.useGlobalPipes(new ValidationPipe({ whitelist: true, forbidNonWhitelisted: true }));
  await app.listen(0, "127.0.0.1");
  return app;
}
```

```typescript
import assert from "node:assert/strict";
import { test } from "node:test";
import { start } from "./app";

test("dependency injection and input validation in a real HTTP request", async () => {
  const app = await start();
  try {
    const origin = await app.getUrl();
    const post = (data: unknown) => fetch(origin + "/notes", {
      method: "POST",
      headers: { "content-type": "application/json" },
      body: JSON.stringify(data),
    });
    const ok = await post({ text: "hello" });
    assert.equal(ok.status, 201);
    assert.deepEqual(await ok.json(), { text: "hello" });
    for (const body of [{ text: 5 }, { text: "ok", extra: true }]) {
      const invalid = await post(body);
      assert.equal(invalid.status, 400);
      await invalid.body?.cancel();
    }
  } finally {
    await app.close();
  }
});
```

```bash
npx --no-install tsc --target ES2022 --module Node16 --experimentalDecorators --emitDecoratorMetadata --strict --outDir dist app.ts app.test.ts
node --test dist/app.test.js
```

## Step-by-Step

1. Save the module and bootstrap in app.ts; save the test in app.test.ts.
2. Compile both using the options below before running the JavaScript test.
3. Once the test passes, add application lifecycle and storage separately.

## Validation

- A real HTTP POST is routed through module/provider injection and returns 201 for a valid body.
- A numeric text field and an extra property both return 400. Both test runs close the app.
- No database, authorization or production rollout is tested.

## Troubleshooting

- If Nest cannot identify a dependency, check provider registration and decorator metadata.
- If input is not validated, check the parameter is typed as a decorated class and the pipe is registered.
- [NestJS Validation](https://docs.nestjs.com/techniques/validation), [version compatibility](https://docs.nestjs.com/faq/versions), and [migration guide](https://docs.nestjs.com/migration-guide).
