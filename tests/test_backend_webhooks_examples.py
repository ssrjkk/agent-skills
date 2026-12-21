"""Run the webhook signing and retry helpers on valid, tampered, stale and rotating deliveries."""

from __future__ import annotations

import re
import runpy
import subprocess
import sys
from pathlib import Path

SKILL = Path(__file__).resolve().parents[1] / ".claude/skills/backend/webhooks"
FENCE = re.compile(r"(?m)^\x60\x60\x60(\w+)\n([\s\S]*?)^\x60\x60\x60$")


def _fences(edition: str) -> list[tuple[str, str]]:
    return FENCE.findall((SKILL / edition).read_text(encoding="utf-8"))


def _blocks() -> dict[str, object]:
    english = _fences("SKILL.md")
    texts = [source for language, source in english if language == "text"]
    return {
        "wire": texts[0],
        "python": next(source for language, source in english if language == "python"),
        "policy": texts[1],
        "output": texts[2],
    }


def test_both_editions_share_identical_code_blocks() -> None:
    english = _fences("SKILL.md")
    assert english == _fences("SKILL.ru.md")
    assert [language for language, _ in english] == ["text", "python", "text", "text"]


def test_demo_script_prints_the_documented_output(tmp_path: Path) -> None:
    script = tmp_path / "webhook_security.py"
    script.write_text(str(_blocks()["python"]), encoding="utf-8")
    run = subprocess.run([sys.executable, str(script)], capture_output=True, text=True, timeout=30, check=False)
    assert run.returncode == 0 and run.stderr == ""
    expected = str(_blocks()["output"]).strip()
    assert run.stdout.strip() == expected
    assert "valid: True" in expected and "tampered body: False" in expected and "stale timestamp: False" in expected
    assert "rotating: True" in expected


def test_verify_edges_rotation_and_retry_schedule(tmp_path: Path) -> None:
    script = tmp_path / "webhook_security.py"
    script.write_text(str(_blocks()["python"]), encoding="utf-8")
    module = runpy.run_path(str(script))
    sign, verify, should_retry, retry_delays = module["sign"], module["verify"], module["should_retry"], module["retry_delays"]
    secret, body, now = "whsec_demo", b'{"id":"evt_1"}', 1_800_000_000

    assert verify(secret, str(now), sign(secret, now, body), body, now) is True
    assert verify(secret, str(now - 300), sign(secret, now - 300, body), body, now) is True
    assert verify(secret, str(now - 301), sign(secret, now - 301, body), body, now) is False
    assert verify(secret, str(now + 301), sign(secret, now + 301, body), body, now) is False
    assert verify(secret, "not-a-time", sign(secret, now, body), body, now) is False
    assert verify(secret, str(now), sign(secret, now, body), body + b" ", now) is False
    assert verify("other_secret", str(now), sign(secret, now, body), body, now) is False
    assert verify(secret, str(now), "v2=" + sign(secret, now, body).removeprefix("v1="), body, now) is False
    rotated = sign("whsec_old", now, body) + " " + sign("whsec_new", now, body)
    assert verify("whsec_new", str(now), rotated, body, now) is True and verify("whsec_old", str(now), rotated, body, now) is True

    assert [status for status in (200, 202, 301, 400, 401, 404, 408, 429, 500, 502, 503) if should_retry(status)] == [408, 429, 500, 502, 503]
    delays = retry_delays(8, seed=7)
    assert delays == retry_delays(8, seed=7) and len(delays) == 8
    assert all(0.0 <= delay <= min(3600.0, 10.0 * 2 ** attempt) for attempt, delay in enumerate(delays))
    assert max(retry_delays(12, base=10.0, cap=3600.0, seed=1)) <= 3600.0
    assert retry_delays(4, seed=7) != retry_delays(4, seed=8)

    wire, policy = str(_blocks()["wire"]), str(_blocks()["policy"])
    for header in ("X-Webhook-Id", "X-Webhook-Timestamp", "X-Webhook-Signature: v1="):
        assert header in wire, header
    for needle in ("full jitter", "Retry-After", "dead-letter", "408, 429, 5xx", "other 4xx"):
        assert needle in policy, needle
