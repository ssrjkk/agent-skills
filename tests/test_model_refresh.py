"""Keep visible recommendations and the runnable tool example consistent."""
from __future__ import annotations

import json
import sys
from pathlib import Path
from types import ModuleType, SimpleNamespace
from urllib.parse import urlsplit

import pytest

ROOT = Path(__file__).resolve().parents[1]


def test_provider_models_are_linked_from_catalog_and_have_review_date() -> None:
    refs = json.loads((ROOT / "models/provider-references.json").read_text(encoding="utf-8"))
    html = (ROOT / "docs/index.html").read_text(encoding="utf-8")
    assert refs["reviewed"] == "2026-12-12"
    assert {item["family"] for item in refs["references"]} == {"openai", "anthropic", "google", "zai"}
    for model in refs["references"]:
        assert urlsplit(model["url"]).scheme == "https"
        assert f'href="{model["url"]}">{model["label"]}</a>' in html
    assert '<span class="model-badge">gemini-3</span>' not in html


@pytest.mark.parametrize("suffix", ["", ".ru"])
def test_bilingual_responses_example_submits_validated_tool_outputs(monkeypatch, capsys, suffix: str) -> None:
    path = ROOT / f".claude/skills/ai/function-calling/SKILL{suffix}.md"
    body = path.read_text(encoding="utf-8")
    code = next(block.split("```", 1)[0] for block in body.split("```python\n")[1:] if "OpenAI()" in block)
    settings = []

    def create(**kwargs):
        settings.append(kwargs)
        if len(settings) == 1:
            calls = [
                SimpleNamespace(type="function_call", call_id="1", name="lookup_sample_weather", arguments='{"city":"Tokyo"}'),
                SimpleNamespace(type="function_call", call_id="2", name="lookup_sample_weather", arguments="[]"),
            ]
            return SimpleNamespace(id="first", output=calls)
        return SimpleNamespace(output=[], output_text="Synthetic response")

    sdk = ModuleType("openai")
    monkeypatch.setattr(sdk, "OpenAI", lambda: SimpleNamespace(responses=SimpleNamespace(create=create)), raising=False)
    monkeypatch.setitem(sys.modules, "openai", sdk)
    monkeypatch.setenv("OPENAI_MODEL", "fixture-model")
    exec(compile(code, str(path), "exec"), {})
    assert len(settings) == 2
    assert all(request["model"] == "fixture-model" for request in settings)
    second = settings[1]
    assert second["previous_response_id"] == "first"
    assert [r["type"] for r in second["input"]] == ["function_call_output", "function_call_output"]
    assert [r["call_id"] for r in second["input"]] == ["1", "2"]
    assert json.loads(second["input"][0]["output"])["synthetic"] is True
    assert "error" in json.loads(second["input"][1]["output"])
    assert capsys.readouterr().out.strip() == "Synthetic response"
