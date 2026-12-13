---
name: deno-runtime
description: "Build secure TypeScript apps with Deno: least-privilege permissions, web-standard APIs, zero-config tooling, and standalone binaries via deno compile. Use for server-side JS without Node."
category: backend
tags: [deno-runtime, backend, russian]
models: [sonnet, opus]
version: "1.0"
language: ru
original: deno-runtime
---
# Deno Runtime

> Используйте типы Request/Response и тестируйте локальный HTTP с сетевым разрешением только для loopback.

## Быстрый старт

Установите поддерживаемый Deno 2. Сторонние зависимости не нужны.

```bash
deno --version
```

## Когда использовать

- Нужны TypeScript и стандартный Web API без отдельного фреймворка.
- Проект может поддерживать явную политику разрешений.

## Лучшие практики

Сервер слушает только loopback. При выполнении не нужны разрешения на файлы, подпроцессы и окружение. Загрузка зависимостей и разрешения процесса — разные вопросы. При подключении пакетов фиксируйте проверенные версии и lockfile.

## Зависимости

Установите поддерживаемый Deno 2. Сторонние зависимости не нужны.

## Примеры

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

## Пошаговый процесс

1. Сохраните обработчик в app.ts, а тест в app_test.ts.
2. Проверьте файлы и выполните тесты с ограниченным разрешением.
3. При необходимости запустите сервер, для остановки нажмите Ctrl+C.

## Валидация

- Реальный HTTP-тест проверяет 200 для GET /health, 405 с Allow для POST и 404 для неизвестного пути.
- Тест закрывает слушатель. Деплой, аутентификация и безопасность песочницы в пример не входят.

## Решение проблем

- При отказе определите конкретный ресурс и выдайте узкое разрешение вместо --allow-all.
- В тесте порт назначается автоматически; если 8000 занят, используйте тест либо измените порт запуска.
- [Разрешения Deno](https://docs.deno.com/runtime/fundamentals/security/) и [Deno.serve](https://docs.deno.com/api/deno/~/Deno.serve).
