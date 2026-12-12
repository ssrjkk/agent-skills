---
name: jest
description: "Write reliable JavaScript tests with Jest: unit tests, mocking, snapshots, coverage, and CI integration. Use for JS/TS testing."
category: qa
tags: [jest, javascript, testing, mocking, coverage, typescript, unit-tests]
models: [sonnet, opus, gpt-6, gemini-3, glm-5]
version: 1.1.0
created: 2026-09-29
updated: 2026-12-12
author: ssrjkk
---
# Jest

> Testing JavaScript and TypeScript with Jest.

## Quick Start

Use Node.js 24. Run the setup commands in a scratch directory, then save the four examples with their shown filenames. Run `npm test -- --ci --runInBand`: expect 4 suites and 7 tests to pass. Running the tests needs no network.

```bash
mkdir jest-demo
cd jest-demo
npm init -y
npm install --save-dev --save-exact jest@30.5.2
npm pkg set scripts.test=jest
```

## When to Use
- Unit tests for JS/TS code
- React/Node component logic
- API and utility function testing
- Coverage and regression suites

## Best Practices

### Test Structure
- Name tests by behavior: `test('adds numbers')`
- Arrange, act, assert per test
- One behavior per test
- Colocate or use `__tests__`

### Matchers & Assertions
- Use natural matchers (`toBe`, `toEqual`, `toContain`)
- Use `expect` with descriptive messages
- Test edge cases and errors
- Prefer `toEqual` for objects

### Mocking
- Mock external modules and side effects
- Use `jestApi.fn()` and `jestApi.spyOn()`
- `clearMocks` clears usage, `resetMocks` also resets implementations, and `restoreMocks` restores spies.
- Avoid over-mocking your own code

### Coverage & CI
- Set coverage thresholds
- Run in CI on every PR
- Use `--ci` and `--coverage`
- Keep tests fast and isolated

## Dependencies

The examples only need Jest, and .cjs selects CommonJS. For TypeScript, follow the [Jest transform setup](https://jestjs.io/docs/getting-started#using-typescript) and run type-checking separately. For time-dependent code, see [fake timers](https://jestjs.io/docs/timer-mocks).

## Examples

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

## Step-by-Step
1. Install Jest and configure for your stack.
2. Add the test script and coverage thresholds.
3. Write focused unit tests.
4. Mock external dependencies.
5. Add edge case and error tests.
6. Run with `--coverage` and review gaps.
7. Wire Jest into CI.
8. Keep tests deterministic and fast.

## Validation

Change `subtotal >= 3000` to `subtotal > 3000` in the shipping example. Only the 3000 case should fail. Revert the change.
1. All tests pass locally and in CI
2. Coverage meets the threshold
3. Mocks are reset between tests
4. Unit tests do not depend on the network or real-time delays
5. Failures pinpoint the behavior

## Troubleshooting
- Flaky tests: remove shared state and timing.
- Over-mocked: mock only boundaries, not internals.
- Slow suite: use `--maxWorkers` and isolate heavy tests.
