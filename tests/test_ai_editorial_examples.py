"""Execute the published examples without a provider key or a network call."""
from __future__ import annotations

import json
import sys
from importlib import import_module
from pathlib import Path
from types import ModuleType, SimpleNamespace
from typing import Any

import pytest

ROOT = Path(__file__).resolve().parents[1]


def example(slug: str, suffix: str, marker: str) -> str:
    text = (ROOT / f".claude/skills/ai/{slug}/SKILL{suffix}.md").read_text(encoding="utf-8")
    return next(
        source for block in text.split("```python\n")[1:]
        if marker in (source := block.split("```", 1)[0])
    )


@pytest.mark.parametrize("suffix", ["", ".ru"])
def test_structured_output_actual_snippets_validate_fallback(monkeypatch, suffix: str) -> None:
    sent = []
    results: list[SimpleNamespace] = []
    record = {"name": "Example", "age": 30, "emails": []}

    def create(**kwargs):
        sent.append(kwargs)
        return results.pop(0)

    sdk = ModuleType("openai")
    monkeypatch.setattr(sdk, "OpenAI", lambda: SimpleNamespace(
        chat=SimpleNamespace(completions=SimpleNamespace(create=create))
    ), raising=False)
    monkeypatch.setitem(sys.modules, "openai", sdk)
    namespace: dict[str, Any] = {}
    for marker in ("def read_json_object", "def extract_json_mode"):
        exec(compile(example("structured-output", suffix, marker), "<skill snippet>", "exec"), namespace)

    def result(state: str = "stop", content: str | None = None, refusal: str | None = None) -> SimpleNamespace:
        message = SimpleNamespace(content=content, refusal=refusal)
        return SimpleNamespace(choices=[SimpleNamespace(finish_reason=state, message=message)])

    validation_error = import_module("jsonschema").ValidationError
    for name, mode in (("extract", "json_schema"), ("extract_json_mode", "json_object")):
        call = namespace[name]
        results.append(result(content=json.dumps(record)))
        assert call("example") == record
        assert sent[-1]["response_format"]["type"] == mode
        cases = (
            (result(content=None, refusal="example refusal"), namespace["ModelRefusal"]),
            (result("length", '{"name":'), namespace["IncompleteResponse"]),
            (result("content_filter"), namespace["IncompleteResponse"]),
            (result(), namespace["IncompleteResponse"]),
            (SimpleNamespace(choices=[]), namespace["IncompleteResponse"]),
            (result(content="{malformed}"), json.JSONDecodeError),
            (result(content="[]"), ValueError),
            (result(content='{"name":"Example","age":-1}'), validation_error),
        )
        for response, expected in cases:
            results.append(response)
            before = len(sent)
            with pytest.raises(expected):
                call("example")
            assert len(sent) == before + 1


@pytest.mark.parametrize("suffix", ["", ".ru"])
def test_prompt_caching_actual_snippets_keep_unknown_billing_fields(monkeypatch, tmp_path, suffix: str) -> None:
    stable = "Non-sensitive example. " * 300
    (tmp_path / "stable-prefix.txt").write_text(stable, encoding="utf-8")
    monkeypatch.chdir(tmp_path)
    requests = []

    def create(**kwargs):
        requests.append(kwargs)
        return SimpleNamespace(usage=None)

    sdk = ModuleType("openai")
    monkeypatch.setattr(sdk, "OpenAI", lambda: SimpleNamespace(responses=SimpleNamespace(create=create)), raising=False)
    monkeypatch.setitem(sys.modules, "openai", sdk)
    namespace: dict[str, Any] = {}
    for marker in ("prompt_cache_breakpoint", "def summarize_openai_cache"):
        exec(compile(example("prompt-caching", suffix, marker), "<skill snippet>", "exec"), namespace)
    assert len(requests) == 1
    request = requests[0]
    assert request["prompt_cache_options"] == {"mode": "explicit", "ttl": "30m"}
    developer, question = request["input"]
    assert developer["content"][0]["text"] == stable
    assert developer["content"][0]["prompt_cache_breakpoint"]["mode"] == "explicit"
    assert "prompt_cache_breakpoint" not in question
    summarize = namespace["summarize_openai_cache"]
    assert all(value is None for value in summarize(None).values())
    usage = SimpleNamespace(input_tokens=1000, input_tokens_details=SimpleNamespace(cached_tokens=400))
    assert summarize(usage) == {
        "input_tokens": 1000, "cache_read_tokens": 400,
        "cache_write_tokens": None, "hit_fraction": 0.4,
    }
    usage.input_tokens_details.cache_write_tokens = 500
    assert summarize(usage)["cache_write_tokens"] == 500
    usage.input_tokens_details.cached_tokens = 0
    assert summarize(usage)["hit_fraction"] == 0
