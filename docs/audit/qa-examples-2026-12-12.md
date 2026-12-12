# QA lesson review · 2026-12-12

The three EN/RU lessons below were checked against primary references and the exact copyable examples. These are tests of the specified educational examples, not measurements of production reliability or model effectiveness.

| Lesson | What was broken | What the new test proves |
| --- | --- | --- |
| [Browser Automation](../skills/browser-automation.html) | The old first example tried to sign in to a placeholder domain, others needed an undocumented server, and a wait for network idle and retries were presented as reliability fixes. | Real Chromium exercises successful results, an empty result and a 503 with intercepted responses and a separate browser context for each case. It asserts the accessible UI and exact query. A mutation that substitutes the empty-state message for the error is rejected. |
| [Test-Driven Development](../skills/test-driven-development.html) | The example left test and implementation files implicit and promised negative-price validation its implementation did not perform. | In each language the wrong comparison causes exactly one intended failure. Restoring the comparison makes all four tests pass. Extracting constants leaves the same tests green. |
| [AI-Assisted Testing](../skills/ai-testing.html) | The old generator sent source to a provider, treated unrestricted response text as runnable code, and recommended regenerating from a coverage threshold. It lacked an independent oracle. | In each language nine tests show that an inputs-only happy path misses both clamp defects, while a contract-derived set catches each at the correct boundary. An additional mutation that removes clamping fails exactly two cases. No provider request is made. |

Replay the exact EN/RU fences:
```bash
python -m pip install -e '.[dev]'
python -m pip install playwright
python -m playwright install chromium
RUN_QA_BROWSER=1 python -m pytest -q tests/test_qa_review_examples.py
```

Without the explicit browser flag the two real-browser tests skip; the two Python lessons still execute on each CI Python version. CI also syntax-checks every Python fence. On Linux a fresh runner may need `python -m playwright install --with-deps chromium`.

Primary references: [Playwright mock APIs](https://playwright.dev/python/docs/mock), [Playwright network](https://playwright.dev/python/docs/network), [Playwright assertions](https://playwright.dev/python/docs/test-assertions), [Agile Alliance on TDD](https://agilealliance.org/glossary/tdd/), [pytest parametrization](https://docs.pytest.org/en/stable/how-to/parametrize.html), and [pytest assertions](https://docs.pytest.org/en/stable/how-to/assert.html).
