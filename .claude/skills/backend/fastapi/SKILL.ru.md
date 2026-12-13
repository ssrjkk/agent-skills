---
name: fastapi
description: "Build and test a typed FastAPI contract with strict requests, filtered responses, and explicit HTTP status codes."
category: backend
tags: [fastapi, backend, russian]
models: [sonnet, opus]
version: 1.1.0
author: ssrjkk
language: ru
original: fastapi
---
# FastAPI

Собери небольшое HTTP API с типизированным контрактом. Упражнение реализует заметки из урока [Проектирование REST API](https://ssrjkk.github.io/agent-skills/skills/rest-api-design.html) и проверяется без запуска сервера.

## Быстрый старт

Создай виртуальное окружение и установи зависимости. Сохрани два блока ниже как `main.py` и `test_notes.py`.

```bash
python -m pip install "fastapi>=0.115,<1" "httpx>=0.27,<1" pytest
python -m pytest -q test_notes.py
```

## Когда использовать

- Python API нужны явные схемы запроса и ответа и документация OpenAPI.
- Хочется проверить маршрутизацию, валидацию и сериализацию вместе, но без настоящей базы.
- Для расписаний, надёжных очередей и тяжёлых вычислений, которым не место внутри запроса, выбери отдельный механизм.

## Примеры

### Приложение: `main.py`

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

### Проверки контракта: `test_notes.py`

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

## Пошагово

1. Раздели входную и выходную модели. Здесь лишние поля и неверные типы на входе отклоняются, а внутренние поля не попадают в ответ.
2. При создании верни `201` и `Location`, по которому можно прочитать ресурс. При конфликте верни `409` и не меняй существующую заметку.
3. Создавай новое приложение для каждого теста. Контекстный менеджер обработает жизненный цикл, если позже появятся ресурсы приложения.
4. Для боевого использования добавь уникальное ограничение в базе и транзакцию. Словарь в памяти одного процесса не обеспечивает корректность параллельных записей.
5. Используй `async def` с неблокирующим вводом-выводом и `await`. Блокирующие драйверы оставляй в синхронном обработчике или подходящем воркере. Смена сигнатуры сама по себе не помогает тяжёлым вычислениям.

## Валидация

Должны пройти все четыре теста. Временно поставь `response_model=None` у POST-маршрута и повтори `test_create_and_follow_location`: тест обязан заметить лишнее внутреннее поле. Затем верни модель.

Упражнение проверяет HTTP-поведение внутри ASGI-приложения, а не сетевые соединения, деплой, производительность, авторизацию, хранение данных или конкурентный доступ. Перед обработкой чувствительных запросов проверь стандартные ответы валидации: они могут включать переданное значение.

## Источники

- [FastAPI: тестирование](https://fastapi.tiangolo.com/tutorial/testing/)
- [FastAPI: фильтрация по модели ответа](https://fastapi.tiangolo.com/tutorial/response-model/)
- [FastAPI: асинхронность](https://fastapi.tiangolo.com/async/)
- [Pydantic: строгий режим](https://docs.pydantic.dev/latest/concepts/strict_mode/)
