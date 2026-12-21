"""Execute the security-headers audit on the weak and hardened response fixtures."""

from __future__ import annotations

import re
import runpy
import subprocess
import sys
from pathlib import Path

SKILL = Path(__file__).resolve().parents[1] / ".claude/skills/security/security-headers"
FENCE = re.compile(r"(?m)^\x60\x60\x60(\w+)\n([\s\S]*?)^\x60\x60\x60$")


def _fences(edition: str) -> list[tuple[str, str]]:
    return FENCE.findall((SKILL / edition).read_text(encoding="utf-8"))


def _blocks() -> dict[str, str | list[str]]:
    english = _fences("SKILL.md")
    texts = [source for language, source in english if language == "text"]
    return {
        "python": next(source for language, source in english if language == "python"),
        "weak": texts[0],
        "strong": texts[1],
        "directives": texts[2],
    }


def test_both_editions_share_identical_code_blocks() -> None:
    english = _fences("SKILL.md")
    assert english == _fences("SKILL.ru.md")
    assert [language for language, _ in english] == ["python", "text", "text", "text"]


def test_audit_flags_the_weak_response_and_passes_the_hardened_one(tmp_path: Path) -> None:
    blocks = _blocks()
    script = tmp_path / "header_audit.py"
    script.write_text(str(blocks["python"]), encoding="utf-8")

    def run(name: str, text: str) -> subprocess.CompletedProcess[str]:
        source = tmp_path / name
        source.write_text(text, encoding="utf-8")
        return subprocess.run([sys.executable, str(script), str(source)], capture_output=True, text=True, timeout=30, check=False)

    weak = run("weak.txt", str(blocks["weak"]))
    assert weak.returncode == 1 and weak.stderr == ""
    lines = weak.stdout.strip().splitlines()
    assert len(lines) == 15
    for prefix in (
        "missing-header x-content-type-options", "missing-header permissions-policy", "missing-header cross-origin-opener-policy",
        "hsts-max-age: max-age is 3600 seconds", "weak-referrer-policy: unsafe-url", "csp-unsafe-script", "csp-wildcard-script",
        "csp-object-src", "csp-base-uri", "info-leak: remove X-Powered-By", "info-leak: hide the server version",
        "cors-wildcard", "cookie-secure: session", "cookie-samesite: session", "cookie-httponly: session cookie session",
    ):
        assert any(line.startswith(prefix) for line in lines), (prefix, lines)

    strong = run("strong.txt", str(blocks["strong"]))
    assert strong.returncode == 0 and strong.stdout.strip() == "Headers OK"


def test_audit_function_edge_cases(tmp_path: Path) -> None:
    script = tmp_path / "header_audit.py"
    script.write_text(str(_blocks()["python"]), encoding="utf-8")
    module = runpy.run_path(str(script))
    audit, parse, max_age, csp_directives = module["audit"], module["parse"], module["max_age"], module["csp_directives"]

    headers, cookies = parse(str(_blocks()["strong"]))
    assert len(cookies) == 2 and audit(headers, cookies) == []
    assert max_age("max-age=31536000; includeSubDomains") == 31536000
    assert csp_directives("default-src 'self'; script-src 'self' 'nonce-abc'")["script-src"] == "'self' 'nonce-abc'"

    without_hsts = {key: value for key, value in headers.items() if key != "strict-transport-security"}
    assert any(problem.startswith("missing-header strict-transport-security") for problem in audit(without_hsts, cookies))
    anonymous = audit({"access-control-allow-origin": "*"}, [], authenticated=False)
    assert not any(problem.startswith("cors-wildcard") for problem in anonymous)
    assert any(problem.startswith("cors-wildcard") for problem in audit({"access-control-allow-origin": "*"}, [], authenticated=True))
    assert any(problem.startswith("cookie-httponly") for problem in audit(headers, ["session=1; Secure; SameSite=Lax"]))
    assert not any(problem.startswith("cookie-httponly") for problem in audit(headers, ["theme=dark; Secure; SameSite=Lax"]))
    wildcard_script = dict(headers, **{"content-security-policy": "default-src 'self'; script-src *; object-src 'none'; frame-ancestors 'none'; base-uri 'self'"})
    assert any(problem.startswith("csp-wildcard-script") for problem in audit(wildcard_script, cookies))


def test_csp_directive_table_lists_the_core_directives() -> None:
    directives = str(_blocks()["directives"])
    for name in ("default-src", "script-src", "style-src", "img-src", "connect-src", "object-src", "base-uri", "form-action", "frame-ancestors"):
        assert name in directives, name
    assert "Report-Only" in directives and "'nonce-<random>'" in directives
