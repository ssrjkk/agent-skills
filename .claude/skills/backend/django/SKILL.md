---
name: django
description: 'Build tested Django HTTP endpoints with explicit input validation, JSON responses, and reproducible boundary tests. Use for Django web backends.'
category: backend
tags: [django, python, web, orm, models, admin, rest, backend]
models: [sonnet, opus, gpt-6, gemini-3, glm-5]
version: 1.1.0
created: 2026-09-26
updated: 2026-12-13
author: ssrjkk
---
# Django

> Build one small HTTP API with a contract that can be replayed without production infrastructure.

## Quick Start
Use a new local directory. Install only the framework needed for the sample, then save the application and test blocks below as two files. The sample handles a quote for 1 through 10 items at 200 cents each and performs no write.

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install "Django>=5.2,<5.3"
```

## When to Use
- Build a predictable JSON endpoint and verify the boundary at which external input is accepted.
- Use one small adapter around business rules before adding a database, workers or an API framework.
- Protect a contract with tests for invalid input, wrong methods and unknown routes.
- Use authentication and persist data only when the task requires it; neither is implemented in this read-only example.

## Best Practices

### HTTP boundary
- Keep one explicit rule for allowed inputs. Reject missing, repeated, decimal and out-of-range values instead of relying on numeric coercion.
- Use integer minor units for currency and document their meaning in the JSON response.
- Distinguish validation errors from method and route errors. Allow HEAD where GET is safe; do not expose a mutation as GET.
- Keep framework integration separate from the pure business rule when the example grows.

### Production safety
- The short test app sets DEBUG=False and uses a throwaway key. In a deployed project configure allowed hosts, CSRF, secrets and HTTPS separately.
- Validate and limit inputs at the boundary. Authentication and authorization are separate from validation.
- Use a fixed production dependency version with updates reviewed. Do not use a development listener or example configuration as the production deployment recipe.
- Test deployment configuration, request logging without secrets, and behavior behind the actual proxy before exposing a service.

## Dependencies
Python 3.12 and Django 5.2 LTS. The tests use Django's built-in client without a listening socket. A REST framework is not needed for this example.

```bash
python -m django --version
```

## Examples
Save the application block as `quote_lab.py` and the test block as `test_quote.py`. Both are complete and share no external database or public endpoint.

```python
import re

import django
from django.conf import settings

settings.configure(
    SECRET_KEY="local-unit-test-only-not-for-deployment",
    ROOT_URLCONF=__name__,
    ALLOWED_HOSTS=["testserver"],
    DEBUG=False,
)
django.setup()

from django.http import JsonResponse
from django.urls import path
from django.views.decorators.http import require_safe


@require_safe
def quote(request):
    values = request.GET.getlist("quantity")
    if len(values) != 1 or re.fullmatch(r"[1-9]|10", values[0]) is None:
        return JsonResponse({"error": "invalid_quantity"}, status=400)
    quantity = int(values[0])
    return JsonResponse({"quantity": quantity, "total_cents": quantity * 200})


urlpatterns = [path("api/quote/", quote)]
```

```python
import unittest

import quote_lab  # configures the isolated app before the test client is used
from django.test import Client


class QuoteContract(unittest.TestCase):
    def setUp(self):
        self.client = Client()

    def test_good_boundaries(self):
        for n in (1, 10):
            with self.subTest(n=n):
                r = self.client.get("/api/quote/", {"quantity": n})
                self.assertEqual(r.status_code, 200)
                self.assertEqual(r.json(), {"quantity": n, "total_cents": n * 200})

    def test_invalid(self):
        for query in ("", "?quantity=0", "?quantity=11", "?quantity=2.5",
                      "?quantity=2&quantity=3", "?quantity=2%0A"):
            with self.subTest(query=query):
                r = self.client.get("/api/quote/" + query)
                self.assertEqual(r.status_code, 400)
                self.assertEqual(r.json(), {"error": "invalid_quantity"})

    def test_method_and_route(self):
        base = "/api/quote/?quantity=2"
        head = self.client.head(base)
        self.assertEqual(head.status_code, 200)
        self.assertEqual(head.content, b"")
        post = self.client.post(base)
        self.assertEqual(post.status_code, 405)
        self.assertEqual(post.headers["Allow"], "GET, HEAD")
        self.assertEqual(self.client.get("/not-found/").status_code, 404)
```

```bash
python -m unittest -v test_quote
```

Expected: 1 and 10 succeed; missing, repeated or malformed quantities return 400; a POST returns 405; an unknown route returns 404. The sample covers the HTTP contract, not authentication, database migration or production uptime.

## Step-by-Step
1. State the allowed inputs and expected status codes.
2. Write an endpoint with an explicit success and validation response.
3. Write tests for both boundaries, bad inputs, wrong methods and routing.
4. Run the tests in a clean environment and verify JSON and status codes.
5. Add storage and access decisions separately, with tests for those boundaries.
6. Observe the actual service through its deployment entry point before real use.

## Validation
- JSON uses the declared names and cents; input rejection is explicit.
- Failure examples do not need network credentials or a shared service.
- HEAD is bodyless, and POST cannot accidentally run the read-only route.
- Treat this as one deterministic local test, not a performance or security certification.

## Troubleshooting
- A 404 with a known route: check the path and the slash policy.
- A surprising 400: inspect the received shape, including repeated query keys.
- Check the documented framework version and matching runtime before debugging a dependency issue.
- [Django tests](https://docs.djangoproject.com/en/5.2/topics/testing/overview/), [HTTP decorators](https://docs.djangoproject.com/en/5.2/topics/http/decorators/), [deployment checks](https://docs.djangoproject.com/en/5.2/howto/deployment/checklist/).
