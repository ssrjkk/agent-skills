"""Checks for the paired, bilingual REST contract and FastAPI exercises."""
from __future__ import annotations

import os
import re
import subprocess
import sys
from pathlib import Path
from typing import Any

import pytest
import yaml

ROOT = Path(__file__).resolve().parents[1]


def fences(skill: str, language: str, syntax: str) -> list[str]:
    name = "SKILL.md" if language == "en" else "SKILL.ru.md"
    source = (ROOT / ".claude/skills/backend" / skill / name).read_text(encoding="utf-8")
    return re.findall(rf"^\x60\x60\x60{syntax}\n(.*?)^\x60\x60\x60$", source, re.M | re.S)


def refs(value: Any) -> list[str]:
    if isinstance(value, dict):
        return [value["$ref"]] if "$ref" in value else [r for node in value.values() for r in refs(node)]
    if isinstance(value, list):
        return [r for node in value for r in refs(node)]
    return []


def run(cwd: Path, *args: str) -> subprocess.CompletedProcess[str]:
    env = {k: v for k, v in os.environ.items() if k not in {"PYTHONPATH", "PYTEST_ADDOPTS"}}
    if optional := os.environ.get("BACKEND_EXAMPLE_DEPS"):
        env["PYTHONPATH"] = optional
    env["PYTEST_DISABLE_PLUGIN_AUTOLOAD"] = "1"
    return subprocess.run(
        [sys.executable, *args], cwd=cwd, env=env, capture_output=True, text=True, check=False, timeout=35
    )


@pytest.mark.parametrize("language", ["en", "ru"])
def test_rest_spec_declares_contract_and_resolves_all_local_references(language: str) -> None:
    (source,) = fences("rest-api-design", language, "yaml")
    spec = yaml.safe_load(source)
    assert spec["openapi"] == "3.1.0"
    assert set(spec["paths"]["/v1/notes"]["post"]["responses"]) == {"201", "409", "422"}
    assert spec["paths"]["/v1/notes"]["post"]["responses"]["201"]["headers"]["Location"]["required"]
    assert set(spec["paths"]["/v1/notes/{slug}"]["get"]["responses"]) == {"200", "404"}
    for link in refs(spec):
        assert link.startswith("#/")
        point = spec
        for part in link[2:].split("/"):
            point = point[part]
        assert isinstance(point, dict), link


@pytest.mark.parametrize("language", ["en", "ru"])
def test_rest_spec_validator_rejects_optional_path_parameter(language: str, tmp_path: Path) -> None:
    if os.environ.get("RUN_BACKEND_EXAMPLES") != "1":
        pytest.skip("Install the example dependencies and set RUN_BACKEND_EXAMPLES=1.")
    (source,) = fences("rest-api-design", language, "yaml")
    target = tmp_path / "openapi.yaml"
    target.write_text(source, encoding="utf-8")
    good = run(tmp_path, "-m", "openapi_spec_validator", target.name)
    assert good.returncode == 0, good.stdout + good.stderr
    changed = source.replace("in: path\n        required: true", "in: path\n        required: false", 1)
    assert changed != source
    target.write_text(changed, encoding="utf-8")
    bad = run(tmp_path, "-m", "openapi_spec_validator", target.name)
    assert bad.returncode != 0 and "required" in bad.stdout + bad.stderr


@pytest.mark.parametrize("language", ["en", "ru"])
def test_fastapi_lesson_rejects_response_field_regression(language: str, tmp_path: Path) -> None:
    if os.environ.get("RUN_BACKEND_EXAMPLES") != "1":
        pytest.skip("Install the example dependencies and set RUN_BACKEND_EXAMPLES=1.")
    app, checks = fences("fastapi", language, "python")
    module = tmp_path / "main.py"
    module.write_text(app, encoding="utf-8")
    (tmp_path / "test_notes.py").write_text(checks, encoding="utf-8")
    good = run(tmp_path, "-B", "-m", "pytest", "-q", "test_notes.py")
    assert good.returncode == 0 and "4 passed" in good.stdout, good.stdout + good.stderr
    module.write_text(app.replace("response_model=NoteOut", "response_model=None", 1), encoding="utf-8")
    bad = run(tmp_path, "-B", "-m", "pytest", "-q", "test_notes.py::test_create_and_follow_location")
    assert bad.returncode == 1 and "internal_state" in bad.stdout and "1 failed" in bad.stdout, bad.stdout + bad.stderr


@pytest.mark.parametrize("language", ["en", "ru"])
def test_fastapi_responses_match_the_handwritten_rest_examples(language: str, tmp_path: Path) -> None:
    if os.environ.get("RUN_BACKEND_EXAMPLES") != "1":
        pytest.skip("Install the example dependencies and set RUN_BACKEND_EXAMPLES=1.")
    app, _ = fences("fastapi", language, "python")
    (spec,) = fences("rest-api-design", language, "yaml")
    (tmp_path / "main.py").write_text(app, encoding="utf-8")
    (tmp_path / "openapi.yaml").write_text(spec, encoding="utf-8")
    result = run(tmp_path, "-B", "-c", """
from pathlib import Path
import yaml
from fastapi.testclient import TestClient
from jsonschema import Draft202012Validator
from main import create_app
spec = yaml.safe_load(Path("openapi.yaml").read_text())

def dereference(node):
    while "$ref" in node:
        target = spec
        for part in node["$ref"][2:].split("/"):
            target = target[part]
        node = target
    return node

with TestClient(create_app()) as client:
    slug = {"slug":"draft", "title":"Hello"}
    endpoint = "/v1/notes"
    pairs = [
        (endpoint, "post", client.post(endpoint, json=slug), 201),
        (endpoint, "post", client.post(endpoint, json=slug), 409),
        (endpoint, "post", client.post(endpoint, json={"slug":"wrong slug"}), 422),
        (endpoint + "/{slug}", "get", client.get(endpoint + "/draft"), 200),
        (endpoint + "/{slug}", "get", client.get(endpoint + "/missing"), 404),
    ]
    for path, method, actual, expected in pairs:
        assert actual.status_code == expected, actual.text
        declared = dereference(spec["paths"][path][method]["responses"][str(expected)])
        schema = dereference(declared["content"]["application/json"]["schema"])
        Draft202012Validator(schema).validate(actual.json())
        for h, metadata in declared.get("headers", {}).items():
            if metadata.get("required"):
                Draft202012Validator(metadata["schema"]).validate(actual.headers[h])
""")
    assert result.returncode == 0, result.stdout + result.stderr
