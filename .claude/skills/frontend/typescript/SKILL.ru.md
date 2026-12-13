---
name: typescript
description: "Моделируйте данные строгим TypeScript и проверяйте внешний ввод перед сужением типов."
category: frontend
tags: [typescript, frontend, russian]
models: [sonnet, opus]
version: 1.1
author: ssrjkk
language: ru
original: typescript
---

# TypeScript

> Строгий пример для Node: проверка формы данных при компиляции отдельно от проверки во время выполнения.

## Быстрый старт
Возьмите пустой каталог и Node.js 24. Сборщик не нужен.

```bash
mkdir ts-stock-lab
cd ts-stock-lab
npm init -y
npm pkg set type=module
npm install --save-dev --save-exact typescript@7.0.2
```

## Когда использовать
- Для устойчивых контрактов и безопасного рефакторинга.
- Оставляйте JSON и прочие внешние данные как `unknown` до проверки.

## Лучшие практики
- Моделируйте успех и ожидаемые ошибки различимыми объединениями.
- Типы стираются при выполнении. Приведение типа не валидирует данные.
- `satisfies` проверяет совместимость, сохраняя выведенный тип выражения (он всё равно может расшириться); добавляйте `as const` только если нужны литеральные типы.

## Зависимости
В примере зафиксирован нативный CLI TypeScript 7.0.2. Если фреймворк или плагин использует API компилятора, проверьте поддержку перед обновлением: 7.0 не предоставляет стабильный программный API.

## Примеры
Создайте эти файлы в каталоге лаборатории.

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

## По шагам
1. Проверьте типы без генерации файлов.
2. Скомпилируйте проект с его конфигом.
3. Запустите полученный JS через Node.js.

```bash
npx tsc --noEmit
npx tsc
node dist/stock.js
```

## Проверка
Ожидайте `demo: 3`. Передайте парсеру `{ sku: 'demo', available: '3' }`: он вернёт ошибку. Замените `available: '3'` в sample: проверка типов должна упасть. Это разные проверки, во время компиляции и выполнения.

## Решение проблем
Запускайте `tsc` без списка файлов, чтобы применился конфиг проекта. Когда схема растёт, используйте поддерживаемый валидатор вместо накопления приведений типов.

[TypeScript 7 release](https://devblogs.microsoft.com/typescript/announcing-typescript-7-0/) · [Narrowing](https://www.typescriptlang.org/docs/handbook/2/narrowing.html) · [satisfies](https://www.typescriptlang.org/docs/handbook/release-notes/typescript-4-9.html) · [TSConfig](https://www.typescriptlang.org/tsconfig/)
