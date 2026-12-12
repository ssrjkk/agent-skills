# Remote registry search: bounded reads and actionable errors

Baseline: `161e8128844df4895cc17e7ca892f8c43491075d`. A registry containing a partial object such as `{}` previously reached relevance scoring and raised an unhandled `KeyError('name')`.

The CLI now limits body reads to 2 MiB plus a single sentinel byte, uses a 10-second socket timeout, parses strict UTF-8 JSON, and validates the fields search actually uses before showing any results. It rejects malformed records, duplicate names, and noncatalog paths. Existing catalog metadata and the legacy list response are allowed. It never silently substitutes local results for a failed remote request.

Reproduction: `python -m pytest -q tests/test_registry.py tests/test_cli.py`. Tests check the checked-in valid catalog, invalid records before partial output, invalid JSON, read bounds, HTTP 503, timeout and a truncated response. A public smoke ran both remote and local `search pytest --domain qa --limit 1`. The successful remote output includes the canonical skill path.

The body limit and validation apply to the Python CLI's remote lookup. They do not change the static site search, and the socket timeout is not a global deadline for every possible transport.
