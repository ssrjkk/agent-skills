---
name: nestjs
description: "Build Node.js server-side applications with NestJS: modules, dependency injection, decorators, and API layers."
category: backend
tags: [nestjs, backend, russian]
models: [sonnet, opus]
version: "1.0"
language: ru
original: nestjs
---
# NestJS

> Поднимите небольшой NestJS 11 и проверьте валидацию DTO настоящим HTTP-запросом на loopback.

## Быстрый старт

Используйте Node.js 22+ и новый каталог. В упражнении NestJS 11 и метаданные legacy-декораторов TypeScript; для других основных версий сверяйтесь с официальным руководством по миграции.

```bash
npm init -y
npm install @nestjs/common@11 @nestjs/core@11 @nestjs/platform-express@11 reflect-metadata rxjs class-validator class-transformer
npm install -D typescript@5.9 @types/node@22
```

## Когда использовать

- Проекту нужны явные модули, внедряемые сервисы и HTTP-контроллеры.
- Нужна проверка переданных данных на границе контроллера.

## Лучшие практики

Типизируйте DTO конкретным классом: интерфейс TypeScript исчезает при компиляции. Подключайте валидацию явно. Для проверки доступа нужны отдельные guards, проверка входных данных их не заменяет. В примере нет хранения.

## Зависимости

Используйте Node.js 22+ и новый каталог. В упражнении NestJS 11 и метаданные legacy-декораторов TypeScript; для других основных версий сверяйтесь с официальным руководством по миграции.

## Примеры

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

## Пошаговый процесс

1. Сохраните модуль и загрузку в app.ts, а тест в app.test.ts.
2. Скомпилируйте оба файла с указанными параметрами и запустите тест JavaScript.
3. После успешного теста отдельно добавляйте хранение и управление процессом.

## Валидация

- Настоящий POST проходит через контроллер и внедрённый сервис; корректный запрос получает 201.
- Число вместо текста и дополнительное поле дают 400. Приложение закрывается после теста.
- База, авторизация и продакшен-деплой не проверяются.

## Решение проблем

- Если Nest не находит зависимость, проверьте регистрацию поставщика и метаданные декораторов.
- Если проверка не работает, проверьте класс параметра и регистрацию ValidationPipe.
- [Валидация NestJS](https://docs.nestjs.com/techniques/validation), [совместимость версий](https://docs.nestjs.com/faq/versions) и [миграция](https://docs.nestjs.com/migration-guide).
