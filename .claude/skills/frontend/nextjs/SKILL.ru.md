---
name: nextjs
description: "Создавайте и проверяйте страницы App Router и типизированные Route Handlers в Next.js."
category: frontend
tags: [nextjs, frontend, russian]
models: [sonnet, opus]
version: 1.1
author: ssrjkk
language: ru
original: nextjs
---

# Next.js

> Разделите серверную страницу и небольшой JSON-эндпоинт через App Router.

## Быстрый старт
Возьмите пустой каталог и Node.js 20.9+ (проверено на Node.js 24). Tailwind, база, аккаунт хостинга и внешний API не нужны.

```bash
mkdir next-stock-lab
cd next-stock-lab
npm init -y
npm pkg set type=module
npm install --save-exact next@16.5.1 react@19.3.1 react-dom@19.3.1
npm install --save-dev --save-exact typescript@6.0.3 @types/node@24.19.5 @types/react@19.3.3 @types/react-dom@19.3.0
mkdir -p 'app/api/stock/[sku]'
```

## Когда использовать
- Для страниц с серверным рендерингом и HTTP-эндпоинтов в том же проекте.
- Обработчики кладите в `route.ts`, страницы в `page.tsx`; не объявляйте оба файла для одного сегмента URL.

## Лучшие практики
- Страницы App Router по умолчанию серверные. Укажите `"use client"` на границе для состояния, обработчиков и браузерных API.
- Ожидайте `params` через await. GET в Route Handler по умолчанию не кешируется; включайте кеш явно и проверяйте свежесть.
- В Next 16 вместо `middleware.ts` используется `proxy.ts`. Proxy не заменяет проверку прав в обработчике или мутации.

## Зависимости
Пример использует Next 16.5.1, React/React DOM 19.3.1 и TypeScript 6.0.3 как проверенную основу сборки Next. Нативный CLI 7.x показан отдельно в скилле TypeScript.

## Примеры
Создайте эти файлы в каталоге лаборатории.

`app/layout.tsx`

```tsx
import type { ReactNode } from "react";

export default function RootLayout({ children }: { children: ReactNode }) {
  return <html lang="en"><body>{children}</body></html>;
}
```

`app/page.tsx`

```tsx
export const metadata = { title: "Inventory lab" };

export default function Home() {
  return <main><h1>Inventory lab</h1><p>Try /api/stock/demo.</p></main>;
}
```

`app/api/stock/[sku]/route.ts`

```ts
export async function GET(
  _request: Request,
  { params }: { params: Promise<{ sku: string }> },
) {
  const { sku } = await params;
  if (!/^[a-z0-9-]{1,20}$/.test(sku)) {
    return Response.json({ error: "invalid_sku" }, { status: 400 });
  }
  if (sku !== "demo") {
    return Response.json({ error: "not_found" }, { status: 404 });
  }
  return Response.json({ sku, available: 3 });
}
```

## По шагам
1. Создайте layout, страницу и обработчик.
2. Соберите и запустите сервер в production-режиме на локальной машине.
3. Завершите работу через Ctrl+C.

```bash
npx next build
npx next start -H 127.0.0.1 -p 5175
```

## Проверка
На http://127.0.0.1:5175/ проверьте заголовок страницы. Для `/api/stock/`: `demo` → 200 и `{"sku":"demo","available":3}`; `missing` → 404 / `not_found`; `ABC` → 400 / `invalid_sku`. Это не проверяет авторизацию, деплой или кеш под нагрузкой.

## Решение проблем
Если динамический эндпоинт отсутствует, проверьте скобки в имени папки и файл App Router `route.ts`. Не добавляйте API-маршрут Pages Router для того же URL.

[Installation](https://nextjs.org/docs/app/getting-started/installation) · [Route Handlers](https://nextjs.org/docs/app/getting-started/route-handlers) · [Proxy](https://nextjs.org/docs/app/getting-started/proxy)
