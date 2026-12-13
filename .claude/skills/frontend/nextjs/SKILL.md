---
name: nextjs
description: "Build and verify Next.js App Router pages and typed Route Handlers."
category: frontend
tags: [nextjs, react, fullstack, app-router, ssr, web]
models: [sonnet, opus, gpt-6, gemini-3, glm-5]
version: 1.1.0
author: ssrjkk
created: 2026-09-20
updated: 2026-12-13
---

# Next.js

> Separate server-rendered UI and a small JSON endpoint using the App Router.

## Quick Start
Use a fresh directory and Node.js 20.9+ (tested on Node.js 24). No Tailwind, database, deployment account, or external API is required.

```bash
mkdir next-stock-lab
cd next-stock-lab
npm init -y
npm pkg set type=module
npm install --save-exact next@16.5.1 react@19.3.1 react-dom@19.3.1
npm install --save-dev --save-exact typescript@6.0.3 @types/node@24.19.5 @types/react@19.3.3 @types/react-dom@19.3.0
mkdir -p 'app/api/stock/[sku]'
```

## When to Use
- Use for server-rendered pages and co-located HTTP endpoints.
- Keep Route Handlers in `route.ts` and pages in `page.tsx`; don't put both at the same URL segment.

## Best Practices
- App Router pages are Server Components by default. Add `"use client"` at the boundary for state, handlers or browser APIs.
- Await route `params`. Current GET Route Handlers are not cached by default; opt into caching explicitly and test freshness.
- In Next 16, `middleware.ts` is deprecated in favor of `proxy.ts`. Proxy is not a substitute for checking access in the handler or mutation.

## Dependencies
The lab pins Next 16.5.1 and React/React DOM 19.3.1. It uses TypeScript 6.0.3 as the explicit Next build baseline; the standalone TypeScript skill covers the native 7.x CLI separately.

## Examples
Create these files in the new lab directory.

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

## Step-by-Step
1. Create the layout, page and route handler.
2. Build, then start the production-mode server locally.
3. Stop with Ctrl+C.

```bash
npx next build
npx next start -H 127.0.0.1 -p 5175
```

## Validation
At http://127.0.0.1:5175/, check the title and heading. Under `/api/stock/`, request `demo` → 200 and `{"sku":"demo","available":3}`; `missing` → 404 / `not_found`; `ABC` → 400 / `invalid_sku`. This does not test auth, deployment, or caching under load.

## Troubleshooting
If the dynamic endpoint is missing, check the brackets in the directory name and use an App Router `route.ts`. Do not add a Pages Router API route for the same endpoint.

[Installation](https://nextjs.org/docs/app/getting-started/installation) · [Route Handlers](https://nextjs.org/docs/app/getting-started/route-handlers) · [Proxy](https://nextjs.org/docs/app/getting-started/proxy)
