"""Run the STRIDE threat-model validator on the draft model and after closing every finding."""

from __future__ import annotations

import json
import re
import runpy
import subprocess
import sys
from pathlib import Path
from typing import Any

SKILL = Path(__file__).resolve().parents[1] / ".claude/skills/security/threat-modeling"
FENCE = re.compile(r"(?m)^\x60\x60\x60(\w+)\n([\s\S]*?)^\x60\x60\x60$")


def _fences(edition: str) -> list[tuple[str, str]]:
    return FENCE.findall((SKILL / edition).read_text(encoding="utf-8"))


def _blocks() -> dict[str, str]:
    english = _fences("SKILL.md")
    texts = [source for language, source in english if language == "text"]
    return {
        "stride": texts[0],
        "model": next(source for language, source in english if language == "json"),
        "validator": next(source for language, source in english if language == "python"),
        "output": texts[1],
    }


def _fixed(model: dict[str, Any]) -> dict[str, Any]:
    fixed: dict[str, Any] = json.loads(json.dumps(model))
    by_id = {threat["id"]: threat for threat in fixed["threats"]}
    by_id["T4"]["mitigation"] = "Verify HMAC signatures with timestamp tolerance before accepting a webhook"
    by_id["T5"].update(status="accepted", rationale="Exports are capped at 5 per hour per tenant and run in a background queue", review="2027-03-31")
    by_id["T6"]["boundary"] = "API to database"
    by_id["T7"]["asset"] = "invoice data"
    by_id["T8"]["stride"] = "Elevation of privilege"
    by_id["T9"]["review"] = "2027-03-31"
    fixed["threats"].append(
        {
            "id": "T10", "boundary": "admin CLI to API", "asset": "session tokens", "stride": "Spoofing",
            "threat": "Operator reuses a personal token that still has admin rights",
            "status": "mitigated", "mitigation": "Short-lived admin tokens on hardware keys with audit logging", "owner": "platform",
        }
    )
    return fixed


def test_both_editions_share_identical_code_blocks() -> None:
    english = _fences("SKILL.md")
    assert english == _fences("SKILL.ru.md")
    assert [language for language, _ in english] == ["text", "json", "python", "text"]


def test_validator_reports_eight_findings_and_accepts_the_fixed_model(tmp_path: Path) -> None:
    blocks = _blocks()
    script = tmp_path / "threat_model_lint.py"
    script.write_text(blocks["validator"], encoding="utf-8")
    model_path = tmp_path / "threat-model.json"
    model_path.write_text(blocks["model"], encoding="utf-8")

    weak = subprocess.run([sys.executable, "threat_model_lint.py", "threat-model.json"], cwd=tmp_path, capture_output=True, text=True, timeout=30, check=False)
    assert weak.returncode == 1 and weak.stderr == ""
    assert weak.stdout.strip().splitlines() == [
        "T4: mitigated threat needs a concrete mitigation",
        "T5: open threat: mitigate it or accept it with a review date",
        'T6: unknown boundary "API to cache"',
        'T7: unknown asset "audit log"',
        'T8: invalid stride "Phishing"',
        "T9: accepted threat needs a rationale and a review date (YYYY-MM-DD)",
        'boundary-without-threats "admin CLI to API"',
        "missing-stride Elevation of privilege",
    ]
    model_path.write_text(json.dumps(_fixed(json.loads(blocks["model"]))), encoding="utf-8")
    fixed = subprocess.run([sys.executable, "threat_model_lint.py", "threat-model.json"], cwd=tmp_path, capture_output=True, text=True, timeout=30, check=False)
    assert fixed.returncode == 0 and fixed.stdout.strip() == "Threat model OK"


def test_validator_edge_cases(tmp_path: Path) -> None:
    script = tmp_path / "threat_model_lint.py"
    script.write_text(_blocks()["validator"], encoding="utf-8")
    lint = runpy.run_path(str(script))["lint"]
    empty_model = lint({"assets": [], "boundaries": [], "threats": []})
    assert empty_model[:2] == ["model: add at least one asset", "model: add at least one trust boundary"]
    assert sum(problem.startswith("missing-stride ") for problem in empty_model) == 6
    base = {"assets": ["tokens"], "boundaries": [{"name": "edge"}], "threats": []}
    full = {
        "id": "T1", "boundary": "edge", "asset": "tokens", "stride": "Spoofing", "threat": "x", "status": "mitigated",
        "mitigation": "Short-lived signed tokens verified on every request", "owner": "platform",
    }
    stride_rest = [
        {**full, "id": "T2", "stride": "Tampering"}, {**full, "id": "T3", "stride": "Repudiation"},
        {**full, "id": "T4", "stride": "Information disclosure"}, {**full, "id": "T5", "stride": "Denial of service"},
        {**full, "id": "T6", "stride": "Elevation of privilege"},
    ]
    assert lint({**base, "threats": [full, *stride_rest]}) == []
    duplicate = lint({**base, "threats": [full, *stride_rest, dict(full)]})
    assert "T1: duplicate id" in duplicate
    placeholder = lint({**base, "threats": [{**full, "mitigation": "TBD"}, *stride_rest]})
    assert any("T1: mitigated threat needs a concrete mitigation" in problem for problem in placeholder)
    bad_review = lint({**base, "threats": [{**full, "status": "accepted", "rationale": "Risk accepted because tokens are short lived", "review": "31.03.2027"}, *stride_rest]})
    assert any(problem.startswith("T1: accepted threat needs a rationale and a review date") for problem in bad_review)
    bad_status = lint({**base, "threats": [{**full, "status": "deferred"}, *stride_rest]})
    assert 'T1: invalid status "deferred"' in bad_status
    empty = lint({**base, "threats": [{**full, "id": ""}]})
    assert "threat: missing id" in empty
    table = _blocks()["stride"]
    for word in ("Spoofing", "Tampering", "Repudiation", "Information disclosure", "Denial of service", "Elevation of privilege"):
        assert word in table, word
    assert "Second run: Threat model OK" in _blocks()["output"]
