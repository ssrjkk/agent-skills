---
name: rest-api-design
description: "Design and validate a complete OpenAPI contract for resource creation, lookup, and predictable errors."
category: backend
tags: [rest, api-design, http, resources, pagination, versioning, openapi]
models: [sonnet, opus, gpt-6, gemini-3, glm-5]
version: 1.1.0
created: 2026-09-25
updated: 2026-12-13
author: ssrjkk
---
# REST API Design

Design and validate the contract before writing handlers. This example is implemented in the [FastAPI](https://ssrjkk.github.io/agent-skills/skills/fastapi.html) lesson; it has no production endpoint or credential.

## Quick Start

In a virtual environment, save the YAML below as `openapi.yaml`, then run:

```bash
python -m pip install "openapi-spec-validator>=0.7,<1"
python -m openapi_spec_validator openapi.yaml
```

## When to Use

- A client needs a stable path, media type and response shape before the backend ships.
- You are reviewing whether an API change breaks existing clients.
- Use a contract test in addition to a spec validator when the risk is a mismatch between the actual response and the document.

## Examples

The create endpoint accepts a slug with 1–32 lowercase ASCII letters, digits or hyphens and a title of 1–80 characters. A repeated slug is a conflict, not an upsert. A successful create returns the canonical read path in `Location`.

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

## Step-by-Step

1. Model the resource and identity separately from the storage engine. Start with create and read paths that solve the client workflow.
2. Write the successful response and at least one failure case per operation. Use `409` for a conflict with existing state and `404` for an absent note. Here `422` covers request validation; other API conventions may use `400`.
3. Keep a stable error structure per response type. Document where framework validation errors differ from domain errors, as the schema above does.
4. Only introduce pagination when adding a collection read. Choose a stable ordering and tie-breaker, specify the limit and cursor behavior, and test concurrent inserts if promising consistency.
5. Check compatibility before release. Adding a required request field, changing an error type, or removing a response field can break clients. A version prefix alone does not preserve compatibility.

## Validation

The validator should accept the complete example. Set the path parameter's `required` to `false`: validation must fail because an OpenAPI path parameter cannot be optional. Restore it and run again. Check local references separately; the repository test traverses each one.

A valid spec alone does not prove a conforming service. The companion FastAPI tests check the status codes, follow `Location`, and verify that internal fields are not exposed.

## References

- [RFC 9110: HTTP status semantics](https://www.rfc-editor.org/rfc/rfc9110.html#section-15)
- [OpenAPI 3.1.0 specification](https://spec.openapis.org/oas/v3.1.0.html)
- [OpenAPI Spec Validator](https://openapi-spec-validator.readthedocs.io/en/latest/cli.html)
