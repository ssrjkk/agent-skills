---
name: fastapi
description: "Build and test a typed FastAPI contract with strict requests, filtered responses, and explicit HTTP status codes."
category: backend
tags: [fastapi, python, api, async, pydantic, openapi, backend]
models: [sonnet, opus, gpt-6, gemini-3, glm-5]
version: 1.1.0
author: ssrjkk
created: 2026-09-20
updated: 2026-12-13
---
# FastAPI

Build a small typed HTTP API. This exercise implements the [REST API Design](https://ssrjkk.github.io/agent-skills/skills/rest-api-design.html) notes contract and tests it without starting a server.

## Quick Start

Create a virtual environment and install the exercise dependencies. Save the two blocks below as `main.py` and `test_notes.py`.

```bash
python -m pip install "fastapi>=0.115,<1" "httpx>=0.27,<1" pytest
python -m pytest -q test_notes.py
```

## When to Use

- Your Python API needs explicit request and response models and OpenAPI documentation.
- You want to test routing, validation and serialization together without a real database.
- Choose a different architecture for scheduled jobs, durable queues, or CPU-heavy work that should not run inside the request.

## Examples

### Application: `main.py`

```python
from typing import Annotated

from fastapi import FastAPI, HTTPException, Response, status
from pydantic import BaseModel, ConfigDict, Field

Slug = Annotated[str, Field(pattern=r"^[a-z0-9-]{1,32}$")]
Title = Annotated[str, Field(min_length=1, max_length=80)]


class NoteInput(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    slug: Slug
    title: Title


class NoteOut(BaseModel):
    slug: Slug
    title: Title


class ApiError(BaseModel):
    detail: str


def create_app() -> FastAPI:
    app = FastAPI(title="Notes workshop", version="1.0.0")
    notes: dict[str, dict[str, str]] = {}

    @app.post(
        "/v1/notes",
        response_model=NoteOut,
        status_code=status.HTTP_201_CREATED,
        responses={
            201: {"headers": {"Location": {"schema": {"type": "string"}}}},
            409: {"model": ApiError, "description": "Slug already exists"},
        },
    )
    def create_note(note: NoteInput, response: Response) -> dict[str, str]:
        if note.slug in notes:
            raise HTTPException(status_code=409, detail="slug already exists")
        saved = {**note.model_dump(), "internal_state": "draft"}
        notes[note.slug] = saved
        response.headers["Location"] = app.url_path_for("get_note", slug=note.slug)
        return saved

    @app.get(
        "/v1/notes/{slug}",
        response_model=NoteOut,
        name="get_note",
        responses={404: {"model": ApiError, "description": "Note not found"}},
    )
    def get_note(slug: str) -> dict[str, str]:
        if slug not in notes:
            raise HTTPException(status_code=404, detail="note not found")
        return notes[slug]

    return app


app = create_app()
```

### Contract tests: `test_notes.py`

```python
from fastapi.testclient import TestClient

from main import create_app


def test_create_and_follow_location():
    data = {"slug": "first-note", "title": "Hello"}
    with TestClient(create_app()) as client:
        created = client.post("/v1/notes", json=data)
        assert created.status_code == 201
        assert created.headers["location"] == "/v1/notes/first-note"
        assert created.json() == data
        read = client.get(created.headers["location"])
        assert read.status_code == 200
        assert read.json() == data


def test_duplicate_does_not_overwrite_and_missing_returns_404():
    original = {"slug": "notes", "title": "Original"}
    with TestClient(create_app()) as client:
        assert client.get("/v1/notes/notes").status_code == 404
        assert client.post("/v1/notes", json=original).status_code == 201
        duplicate = client.post("/v1/notes", json={**original, "title": "New"})
        assert duplicate.status_code == 409
        assert duplicate.json() == {"detail": "slug already exists"}
        assert client.get("/v1/notes/notes").json() == original


def test_invalid_body_does_not_create_a_note():
    with TestClient(create_app()) as client:
        for rejected in [
            {"slug": "bad slug", "title": "Hello"},
            {"slug": "typed", "title": 42},
            {"slug": "extra", "title": "Hello", "internal_state": "published"},
        ]:
            result = client.post("/v1/notes", json=rejected)
            assert result.status_code == 422
            assert isinstance(result.json()["detail"], list)
        assert client.get("/v1/notes/typed").status_code == 404
        assert client.get("/v1/notes/extra").status_code == 404


def test_schema_documents_the_public_contract():
    with TestClient(create_app()) as client:
        spec = client.get("/openapi.json").json()
        create = spec["paths"]["/v1/notes"]["post"]["responses"]
        assert {"201", "409", "422"} <= create.keys()
        assert "Location" in create["201"]["headers"]
        assert "internal_state" not in spec["components"]["schemas"]["NoteOut"]["properties"]
```

## Step-by-Step

1. Describe different input and output models. This example rejects extra and incorrectly typed input fields and excludes internal fields from the response.
2. On creation return `201` and a `Location` the client can follow. On duplicate return `409` without altering the existing note.
3. Create a fresh application per test. The context manager handles lifespan if the app acquires resources later.
4. In a production version use a unique database constraint and a transaction. Do not rely on this example's process-local dictionary to make concurrent writes exclusive.
5. Use `async def` with awaited nonblocking I/O. Keep blocking drivers in a synchronous handler or use a suitable worker; CPU-bound jobs are not made concurrent simply by changing the handler signature.

## Validation

All four tests should pass. Set the POST route's response model to `None` and rerun `test_create_and_follow_location`: the test must detect the extra internal field. Restore the model before use.

The exercise covers HTTP behavior inside the ASGI process, not sockets, a deployment, performance, authentication, persistence, or concurrency. Review the framework default validation responses before exposing sensitive payloads; validation details can include input.

## References

- [FastAPI: Testing](https://fastapi.tiangolo.com/tutorial/testing/)
- [FastAPI: Response model and filtering](https://fastapi.tiangolo.com/tutorial/response-model/)
- [FastAPI: Concurrency and async](https://fastapi.tiangolo.com/async/)
- [Pydantic: strict mode](https://docs.pydantic.dev/latest/concepts/strict_mode/)
