---
name: rest-api-design
description: "Design and validate a complete OpenAPI contract for resource creation, lookup, and predictable errors."
category: backend
tags: [rest-api-design, backend, russian]
models: [sonnet, opus]
version: 1.1.0
language: ru
original: rest-api-design
author: ssrjkk
---
# Проектирование REST API

Спроектируй и проверь контракт до написания обработчиков. Этот пример реализован в уроке [FastAPI](https://ssrjkk.github.io/agent-skills/skills/fastapi.html); боевой адрес и учётные данные не нужны.

## Быстрый старт

В виртуальном окружении сохрани YAML ниже как `openapi.yaml` и запусти:

```bash
python -m pip install "openapi-spec-validator>=0.7,<1"
python -m openapi_spec_validator openapi.yaml
```

## Когда использовать

- Клиенту заранее нужны стабильный путь, тип содержимого и форма ответа.
- Нужно проверить, сломает ли обновление существующих клиентов.
- Если риск в расхождении ответа с документацией, к валидатору спецификации добавь тест реального контракта.

## Примеры

Создание принимает идентификатор длиной от 1 до 32 символов: строчные латинские буквы, цифры или дефисы. Заголовок содержит от 1 до 80 символов. Повторный идентификатор вызывает конфликт, а не перезапись. При успехе `Location` содержит путь для чтения новой заметки.

```yaml
openapi: 3.1.0
info:
  title: Notes workshop
  version: 1.0.0
paths:
  /v1/notes:
    post:
      summary: Create a note
      requestBody:
        required: true
        content:
          application/json:
            schema:
              $ref: '#/components/schemas/NoteInput'
      responses:
        '201':
          description: Note created
          headers:
            Location:
              description: Path to the newly created note
              required: true
              schema: {type: string}
          content:
            application/json:
              schema:
                $ref: '#/components/schemas/Note'
        '409':
          $ref: '#/components/responses/Conflict'
        '422':
          description: Valid JSON that does not match the request schema
          content:
            application/json:
              schema:
                type: object
                required: [detail]
                properties:
                  detail:
                    type: array
                    items:
                      type: object
                      required: [loc, msg, type]
                      properties:
                        loc: {type: array}
                        msg: {type: string}
                        type: {type: string}
  /v1/notes/{slug}:
    parameters:
      - name: slug
        in: path
        required: true
        schema: {type: string}
    get:
      summary: Read a note
      responses:
        '200':
          description: Note found
          content:
            application/json:
              schema:
                $ref: '#/components/schemas/Note'
        '404':
          description: No note has this slug
          content:
            application/json:
              schema:
                $ref: '#/components/schemas/ApiError'
components:
  responses:
    Conflict:
      description: A note with this slug already exists; no overwrite occurred
      content:
        application/json:
          schema:
            $ref: '#/components/schemas/ApiError'
  schemas:
    NoteInput:
      type: object
      additionalProperties: false
      required: [slug, title]
      properties:
        slug: {type: string, pattern: '^[a-z0-9-]{1,32}$'}
        title: {type: string, minLength: 1, maxLength: 80}
    Note:
      $ref: '#/components/schemas/NoteInput'
    ApiError:
      type: object
      required: [detail]
      properties:
        detail: {type: string}
```

## Пошагово

1. Определи ресурс и его идентификатор независимо от базы. Начни с создания и чтения, которые закрывают сценарий клиента.
2. Для каждого метода опиши успешный ответ и хотя бы одну ошибку. `409` означает конфликт с текущим состоянием, `404` означает отсутствие заметки. Здесь запрос с неверными полями получает `422`; в другом контракте может использоваться `400`.
3. Не меняй форму ошибок без необходимости. Если ошибки валидации фреймворка и предметной области различаются, задокументируй обе, как в схеме выше.
4. Добавляй пагинацию, когда появится чтение списка. Определи стабильный порядок и дополнительный ключ при равенстве, лимит и поведение курсора. Если обещаешь консистентность, проверь параллельные вставки.
5. До выпуска проверь обратную совместимость. Новое обязательное поле запроса, смена типа ошибки и удаление поля ответа могут сломать клиента. Префикс версии сам по себе ничего не гарантирует.

## Валидация

Валидатор должен принять полный пример. Укажи `required: false` у параметра пути: проверка обязана завершиться ошибкой, потому что параметр пути OpenAPI не может быть необязательным. Затем верни значение и повтори запуск. Ссылки проверяй отдельно: тест репозитория разрешает каждую локальную ссылку.

Валидная спецификация не доказывает, что реальный сервис ей соответствует. Урок FastAPI проверяет коды ответа, читает заметку по `Location` и убеждается, что внутренние поля не попадают наружу.

## Источники

- [RFC 9110: семантика кодов HTTP](https://www.rfc-editor.org/rfc/rfc9110.html#section-15)
- [Спецификация OpenAPI 3.1.0](https://spec.openapis.org/oas/v3.1.0.html)
- [OpenAPI Spec Validator](https://openapi-spec-validator.readthedocs.io/en/latest/cli.html)
