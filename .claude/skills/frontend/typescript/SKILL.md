---
name: typescript
description: "Model JavaScript data with strict TypeScript and validate runtime input before narrowing."
category: frontend
tags: [typescript, javascript, typing, generics, static-analysis, tooling]
models: [sonnet, opus, gpt-6, gemini-3, glm-5]
version: 1.1.0
author: ssrjkk
created: 2026-09-20
updated: 2026-12-13
---

# TypeScript

> A strict Node CLI example separating compile-time shape checks from runtime validation.

## Quick Start
Use a fresh directory with Node.js 24. No bundler is needed.

```bash
mkdir ts-stock-lab
cd ts-stock-lab
npm init -y
npm pkg set type=module
npm install --save-dev --save-exact typescript@7.0.2
```

## When to Use
- Use for stable contracts and safer refactors.
- Keep parsed JSON, request payloads and other untrusted data `unknown` until validation.

## Best Practices
- Use discriminated unions for success and expected failures.
- TypeScript erases types at runtime. Structural assertions are not validators.
- `satisfies` checks assignability while keeping the expression's inferred type (which can still widen); add `as const` only when literal inference is intentional.

## Dependencies
Pin the native TypeScript CLI at 7.0.2. If a framework or build plugin embeds the compiler API, check its support policy before an upgrade: the 7.0 release does not offer a stable programmatic API.

## Examples
Create these files in the new lab directory.

`tsconfig.json`

```json
{
  "compilerOptions": {
    "target": "ES2022",
    "module": "NodeNext",
    "rootDir": ".",
    "outDir": "dist",
    "strict": true,
    "noUncheckedIndexedAccess": true,
    "noEmitOnError": true,
    "types": []
  },
  "include": ["stock.ts"]
}
```

`stock.ts`

```ts
type Stock = { sku: string; available: number };
type Result = { ok: true; value: Stock } | { ok: false; message: string };

export function parseStock(input: unknown): Result {
  if (typeof input === "object" && input !== null &&
      "sku" in input && typeof input.sku === "string" &&
      "available" in input && typeof input.available === "number" &&
      Number.isSafeInteger(input.available) && input.available >= 0) {
    return { ok: true, value: { sku: input.sku, available: input.available } };
  }
  return { ok: false, message: "Invalid stock data" };
}

const sample = { sku: "demo", available: 3 } as const satisfies Stock;
const raw: unknown = JSON.parse(JSON.stringify(sample));
const result = parseStock(raw);
console.log(result.ok ? `${result.value.sku}: ${result.value.available}` : result.message);
```

## Step-by-Step
1. Check types without emitting files.
2. Compile with the project config.
3. Run the emitted JS in Node.js.

```bash
npx tsc --noEmit
npx tsc
node dist/stock.js
```

## Validation
Expect `demo: 3`. Pass `{ sku: 'demo', available: '3' }` to the parser: expect an error result. Set `available: '3'` in the sample instead: type checking must fail. These are separate static and runtime checks.

## Troubleshooting
Run `tsc` without explicit file arguments to load the project settings. When a real schema grows, adopt a maintained runtime validator rather than accumulating assertions.

[TypeScript 7 release](https://devblogs.microsoft.com/typescript/announcing-typescript-7-0/) · [Narrowing](https://www.typescriptlang.org/docs/handbook/2/narrowing.html) · [satisfies](https://www.typescriptlang.org/docs/handbook/release-notes/typescript-4-9.html) · [TSConfig](https://www.typescriptlang.org/tsconfig/)
