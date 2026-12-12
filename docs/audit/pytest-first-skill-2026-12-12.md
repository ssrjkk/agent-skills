# pytest lesson: evidence and limits

Reviewed 2026-12-12 by ssrjkk's Agent Skills project. Scope: both language versions of the README's first skills example.

| Check | Result | Evidence |
| --- | --- | --- |
| Previous examples | The basic case ran. Three snippets referenced missing application code, a missing fixture, or an undefined coroutine. The mock asserted the replacement rather than exercising a caller. | [Previous English skill](https://github.com/ssrjkk/agent-skills/blob/5fb0fd5eb2a63bbfcff4818de33cfc85bfb25d02/.claude/skills/qa/pytest/SKILL.md) and [Russian skill](https://github.com/ssrjkk/agent-skills/blob/5fb0fd5eb2a63bbfcff4818de33cfc85bfb25d02/.claude/skills/qa/pytest/SKILL.ru.md). |
| Technical review | Checked case IDs, fixture lifetime, and cache-dependent flags against upstream docs. The offline async example needs no plugin; the mock now observes an application call. | [Parametrization](https://docs.pytest.org/en/stable/how-to/parametrize.html), [fixtures](https://docs.pytest.org/en/stable/how-to/fixtures.html), [cache](https://docs.pytest.org/en/stable/how-to/cache.html), [async markers](https://pytest-asyncio.readthedocs.io/en/stable/reference/markers/index.html). |
| Reproduction | CI assembles the examples exactly as printed from each translation, then runs them with third-party plugins disabled. | `python -m pytest -q tests/test_pytest_skill_examples.py`. |
| Effectiveness in the lab | Both versions pass seven cases. Reintroducing the one-character threshold bug must fail only the exact-boundary test. | The second run in the same regression test asserts one failure, six passes, and the exact case ID. |
| Limits | This does not measure reader completion, real-service integration, or the correctness of other lessons. | Record those independently rather than treating syntax, links, or coverage as a content review. |
