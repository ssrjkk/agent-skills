# Django and Express skill checks

Reviewed December 13, 2026 UTC in English and Russian. The old Django
quick start produced an empty project whose routes did not demonstrate
the API in the examples. The Express quick start tried to run a file the
reader had not created, and separate route snippets relied on undefined
data or middleware. The replacements are small but complete: each
language contains an app and tests that can be copied into an empty
directory with only the stated framework dependency.

Both samples implement the same read-only quote: exactly one integer
quantity from 1 to 10, with totals in minor currency units. We ran the
actual code blocks as written with Django 5.2.20/Python 3.12 (Django's test
client) and Express 5.3.0/Node 24.24 (real loopback HTTP on an ephemeral
port). The tests cover the two valid boundaries, missing/out-of-range
quantities, decimal and duplicate quantities, a trailing newline that
must not be coerced to an integer, bodyless HEAD, 405 with Allow, and 404.

Reproduction: install each framework as shown in its skill, set
`DJANGO_SKILL_PYTHON` to the Python executable and
`EXPRESS_SKILL_NODE_MODULES` to the directory containing the Express
install, then run `python -m pytest -q tests/test_http_framework_skill_examples.py`.
The test explicitly selects TAP so the Node output check does not depend
on its default reporter.

This is a local HTTP contract regression, not an evaluation of user
authentication, persistence, deployed proxies, or production performance.
References: [Django testing](https://docs.djangoproject.com/en/5.2/topics/testing/overview/),
[Django HTTP decorators](https://docs.djangoproject.com/en/5.2/topics/http/decorators/),
[Django deployment checklist](https://docs.djangoproject.com/en/5.2/howto/deployment/checklist/),
[Express 5 API](https://expressjs.com/en/5x/api.html),
[Express 5 migration](https://expressjs.com/en/guide/migrating-5.html),
and [error handling](https://expressjs.com/en/guide/error-handling.html).

This batch also corrects test-only typing errors that blocked the previous
Spark/Search release. The preflight ran the exact CI scope,
`mypy src/ tests/`, including the repaired fixtures.
