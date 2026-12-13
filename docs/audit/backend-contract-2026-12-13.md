# Backend contract review · 2026-12-13

| Material | Previous failure | Now verified |
| --- | --- | --- |
| [FastAPI](../skills/fastapi.html) | Startup pointed at a file the reader had not assembled. One install command used pip's unsupported `-D` switch. Disconnected snippets assumed missing imports, a running database, or an unimplemented email task. | The exact two EN/RU Python blocks run as one application and four tests. They verify creation and a followable Location, preserved state on duplicate, rejection of invalid input, and a documented public response. Disabling response filtering makes the test fail on the exact extra field. |
| [REST API Design](../skills/rest-api-design.html) | The purported example had an unresolved OpenAPI schema reference, no working validation command, and JSON with comments. | Both YAML blocks pass the real OpenAPI validator. The negative control makes a required path parameter optional and is rejected. Repository checks also resolve each local reference and use JSON Schema to verify real FastAPI responses against the handwritten spec for 200, 201, 404, 409 and 422. |

This is an offline ASGI workshop, not a service resilience, security or throughput benchmark. It does not test network sockets, authentication, concurrency, a database or a production deployment.

Replay with Python 3.12 and the tested dependency versions in an isolated environment:

```bash
python -m pip install -e ".[dev]"
python -m pip install fastapi==0.168.0 httpx==0.29.0 pydantic==2.14.4 openapi-spec-validator==0.9.0
RUN_BACKEND_EXAMPLES=1 python -m pytest -q tests/test_backend_review_examples.py
```

On PowerShell set `$env:RUN_BACKEND_EXAMPLES = "1"` before the pytest command. Without the flag, CI still checks both editions' OpenAPI paths, status declarations and local references and syntax-checks Python fences; it doesn't install the optional API framework and spec validator.

Primary references: [FastAPI testing](https://fastapi.tiangolo.com/tutorial/testing/), [response models](https://fastapi.tiangolo.com/tutorial/response-model/), [Pydantic strict mode](https://docs.pydantic.dev/latest/concepts/strict_mode/), [RFC 9110 status codes](https://www.rfc-editor.org/rfc/rfc9110.html#section-15), [OpenAPI 3.1.0](https://spec.openapis.org/oas/v3.1.0.html).
