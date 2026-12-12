---
name: jest
description: "Write reliable JavaScript tests with Jest: unit tests, mocking, snapshots, coverage, and CI integration. Use for JS/TS testing."
category: qa
tags: [jest, qa, russian]
models: [sonnet, opus]
version: 1.1.0
updated: 2026-12-12
language: ru
original: jest
author: ssrjkk
---
# Jest (Джест)

> Тестирование JavaScript и TypeScript через Jest.

## Быстрый старт

Нужен Node.js 24. В отдельной папке выполните команды ниже, затем сохраните четыре примера в файлы с указанными именами. Запустите `npm test -- --ci --runInBand`: должны пройти 4 набора и 7 тестов. Во время запуска тестов сеть не нужна.

```bash
mkdir jest-demo
cd jest-demo
npm init -y
npm install --save-dev --save-exact jest@30.5.2
npm pkg set scripts.test=jest
```

## Когда использовать
- Юнит-тесты JS/TS кода
- Логика React/Node компонентов
- Тестирование API и утилит
- Покрытие и регрессионные сьюты

## Лучшие практики

### Структура тестов
- Имена по поведению: `test('adds numbers')`
- Arrange, act, assert на тест
- Одно поведение на тест
- Colocate или `__tests__`

### Матчеры и ассерты
- Естественные матчеры (`toBe`, `toEqual`, `toContain`)
- `expect` с описательными сообщениями
- Edge cases и ошибки
- Для объектов — `toEqual`

### Моки
- Мокайте внешние модули и сайд-эффекты
- `jestApi.fn()` и `jestApi.spyOn()`
- `clearMocks` очищает историю вызовов, `resetMocks` также сбрасывает реализации, `restoreMocks` восстанавливает оригинальные методы.
- Не перемокивайте свой код

### Покрытие и CI
- Пороги покрытия
- CI на каждом PR
- `--ci` и `--coverage`
- Быстрые и изолированные тесты

## Зависимости

Примерам нужен только Jest. Расширение .cjs явно выбирает CommonJS. Для TypeScript настройте трансформацию по [документации Jest](https://jestjs.io/docs/getting-started#using-typescript) и отдельно запускайте проверку типов. Для таймеров смотрите [подмену времени](https://jestjs.io/docs/timer-mocks).

## Примеры

### `sum.test.cjs`
```javascript
const {expect, test} = require('@jest/globals');

function add(a, b) {
  return a + b;
}

test('adds two numbers', () => {
  expect(add(2, 3)).toBe(5);
});
```

### `users.test.cjs`
```javascript
const {expect, jest: jestApi, test} = require('@jest/globals');

async function loadNames(fetchUsers) {
  const users = await fetchUsers({active: true});
  return users.map((user) => user.name);
}

test('loads and transforms active users', async () => {
  const fetchUsers = jestApi.fn().mockResolvedValue([{id: 1, name: 'Alice'}]);
  await expect(loadNames(fetchUsers)).resolves.toEqual(['Alice']);
  expect(fetchUsers).toHaveBeenCalledTimes(1);
  expect(fetchUsers).toHaveBeenCalledWith({active: true});
});
```

### `shipping.test.cjs`
```javascript
const {expect, test} = require('@jest/globals');

function shippingFee(subtotal) {
  return subtotal >= 3000 ? 0 : 299;
}

test.each([[2999, 299], [3000, 0], [3001, 0]])(
  'subtotal %i has shipping fee %i',
  (subtotal, fee) => expect(shippingFee(subtotal)).toBe(fee),
);
```

### `port.test.cjs`
```javascript
const {expect, jest: jestApi, test} = require('@jest/globals');

function configurePort(port, logger) {
  if (!Number.isInteger(port) || port < 1 || port > 65535) {
    logger.warn('invalid port');
    throw new RangeError('port must be an integer from 1 to 65535');
  }
  return {port};
}

test('accepts a valid port', () => {
  expect(configurePort(8080, {warn: jestApi.fn()})).toEqual({port: 8080});
});

test('rejects port zero and reports why', () => {
  const logger = {warn() {}};
  const spy = jestApi.spyOn(logger, 'warn');
  try {
    expect(() => configurePort(0, logger)).toThrow(RangeError);
    expect(spy).toHaveBeenCalledWith('invalid port');
  } finally {
    spy.mockRestore();
  }
});
```

## Пошаговое руководство
1. Установите Jest и настройте под ваш стек.
2. Добавьте test-скрипт и пороги покрытия.
3. Напишите сфокусированные юнит-тесты.
4. Мокайте внешние зависимости.
5. Добавьте edge case и error тесты.
6. Прогоните с `--coverage` и просмотрите пробелы.
7. Подключите Jest в CI.
8. Держите тесты детерминированными и быстрыми.

## Валидация

Измените `subtotal >= 3000` на `subtotal > 3000` в примере доставки: должен упасть ровно случай на 3000. Верните исходное условие.
1. Все тесты проходят локально и в CI
2. Покрытие соответствует порогу
3. Моки сбрасываются между тестами
4. Модульные тесты не зависят от сети и реальных задержек
5. Фейлы указывают на поведение

## Устранение неполадок
- Флаки: уберите общее состояние и тайминг.
- Пере-моки: мокайте границы, не внутренности.
- Медленный сьют: `--maxWorkers` и изоляция тяжёлых тестов.
