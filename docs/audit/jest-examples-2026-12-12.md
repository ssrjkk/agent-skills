# Jest: evidence and limits

Reviewed 2026-12-12. Scope: the Jest skill in both languages; not a claim about all JavaScript frameworks or the full library.

- Before: the quickstart installed packages but did not configure a TypeScript runner; three code blocks depended on code missing from the lesson. An unqualified `toThrow()` could pass for an unrelated exception.
- Now: four independent CommonJS files demonstrate assertions, an injected async dependency, boundary inputs, and a spy restored even when assertions fail. The instruction separates real project coverage from the inline teaching examples.
- Reproduced on Node v24.24.0 / Jest 30.5.2 by copying the four fenced examples from each language to a clean temp project and running `npm test -- --ci --runInBand`. Both returned 4 suites and 7 passing tests. With `>= 3000` changed to `> 3000`, each run reported exactly 1 failure and 6 passes, at subtotal 3000.
- Primary sources: [TypeScript setup](https://jestjs.io/docs/getting-started#using-typescript), [mock lifecycle](https://jestjs.io/docs/mock-function-api), [exception assertions](https://jestjs.io/docs/expect#tothrowerror), [fake timers](https://jestjs.io/docs/timer-mocks).
- Limits: runtime tests here were local, not a live-service test or a measurement of learner completion. No new runtime dependency is shipped in the library.
