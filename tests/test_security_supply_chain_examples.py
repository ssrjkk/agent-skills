"""Execute the supply-chain requirements auditor on weak and hardened fixtures."""

from __future__ import annotations

import re
import runpy
import subprocess
import sys
from pathlib import Path

SKILL = Path(__file__).resolve().parents[1] / ".claude/skills/security/supply-chain"
FENCE = re.compile(r"(?m)^\x60\x60\x60(\w+)\n([\s\S]*?)^\x60\x60\x60$")
DIGEST = "a" * 64


def _fences(edition: str) -> list[tuple[str, str]]:
    return FENCE.findall((SKILL / edition).read_text(encoding="utf-8"))


def _blocks() -> dict[str, object]:
    english = _fences("SKILL.md")
    texts = [source for language, source in english if language == "text"]
    return {
        "python": next(source for language, source in english if language == "python"),
        "weak": texts[0],
        "strong": texts[1],
        "checklist": texts[2],
    }


def test_both_editions_share_identical_code_blocks() -> None:
    english = _fences("SKILL.md")
    assert english == _fences("SKILL.ru.md")
    assert [language for language, _ in english] == ["python", "text", "text", "text"]


def test_auditor_flags_the_weak_lock_and_accepts_the_hardened_one(tmp_path: Path) -> None:
    blocks = _blocks()
    script = tmp_path / "requirements_audit.py"
    script.write_text(str(blocks["python"]), encoding="utf-8")

    def run(name: str, text: str) -> subprocess.CompletedProcess[str]:
        source = tmp_path / name
        source.write_text(text, encoding="utf-8")
        return subprocess.run([sys.executable, str(script), str(source)], capture_output=True, text=True, timeout=30, check=False)

    weak = run("requirements-weak.txt", str(blocks["weak"]))
    assert weak.returncode == 1 and weak.stderr == ""
    lines = weak.stdout.strip().splitlines()
    assert len(lines) == 8
    for prefix in (
        "2: unpinned", "2: missing-hash", "3: missing-hash", "4: mutable-source", "5: editable-install",
        "6: trusted-host", "7: extra-index", "8: missing-hash",
    ):
        assert any(line.startswith(prefix) for line in lines), (prefix, lines)
    strong = run("requirements-strong.txt", str(blocks["strong"]))
    assert strong.returncode == 0 and strong.stdout.strip() == "Requirements OK"


def test_audit_function_edge_cases(tmp_path: Path) -> None:
    script = tmp_path / "requirements_audit.py"
    script.write_text(str(_blocks()["python"]), encoding="utf-8")
    audit = runpy.run_path(str(script))["audit"]
    assert audit(f"flask==3.0.0 --hash=sha256:{DIGEST}") == []
    assert audit(f'tomli==2.0.1 ; python_version < "3.11" --hash=sha256:{DIGEST}') == []
    assert audit(f"pkg @ https://files.example.com/pkg-1.0.whl#sha256={DIGEST}") == []
    assert audit(f"pkg @ git+https://github.com/acme/pkg.git@{'b' * 40}") == []
    assert any("mutable-source" in problem for problem in audit("pkg @ git+https://github.com/acme/pkg.git@main"))
    assert any("index-url" in problem for problem in audit("--index-url http://pypi.example.com/simple"))
    assert audit("--index-url https://pypi.org/simple") == []
    problems = audit("pkg>=1.0")
    assert len(problems) == 2 and problems[0].startswith("1: unpinned") and problems[1].startswith("1: missing-hash")
    assert audit("# pkg>=1.0 and -e .") == []
    assert any("missing-hash" in problem for problem in audit("pkg==1.0 --hash=sha256:abc123"))


def test_checklist_covers_ci_sbom_and_provenance() -> None:
    checklist = str(_blocks()["checklist"])
    for needle in ("--require-hashes", "npm ci", "extra-index-url", "40-char commit hash", "commit SHA", "permissions: {}", "sbom", "provenance", "typosquatting"):
        assert needle in checklist, needle
