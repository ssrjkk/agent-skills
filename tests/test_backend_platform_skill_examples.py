"""Opt-in loopback tests for the exact .NET, Laravel, and Spring skill snippets."""
from __future__ import annotations

import contextlib
import http.client
import json
import os
import re
import signal
import subprocess
import time
from pathlib import Path

import pytest

SKILLS = Path(__file__).resolve().parents[1] / ".claude/skills/backend"
STACKS = (
    ("dotnet", 5080, "RUN_DOTNET_SKILL"),
    ("laravel", 5081, "RUN_LARAVEL_SKILL"),
    ("spring-boot", 5082, "RUN_SPRING_SKILL"),
)


def _request(port: int, endpoint: str) -> tuple[int, object]:
    connection = http.client.HTTPConnection("127.0.0.1", port, timeout=2)
    try:
        connection.request("GET", endpoint)
        reply = connection.getresponse()
        assert reply.getheader("content-type", "").lower().startswith("application/json")
        return reply.status, json.loads(reply.read())
    finally:
        connection.close()


@pytest.mark.parametrize(("stack", "port", "opt_in"), STACKS)
def test_backend_platform_skill_example(stack: str, port: int, opt_in: str, tmp_path: Path) -> None:
    if os.environ.get(opt_in) != "1":
        pytest.skip(f"Set {opt_in}=1 with the documented runtime and tools on PATH")
    docs = [SKILLS / stack / file for file in ("SKILL.md", "SKILL.ru.md")]
    examples = [
        [(m.group(1), m.group(2)) for m in re.finditer(
            r"(?m)^\x60\x60\x60(\w+)\n([\s\S]*?)^\x60\x60\x60$", doc.read_text()
        )]
        for doc in docs
    ]
    assert examples[0] == examples[1]
    code = examples[0]
    scripts = [source for lang, source in code if lang == "bash"]
    assert len(scripts) == 3
    env = {
        **os.environ,
        "DOTNET_CLI_HOME": str(tmp_path),
        "DOTNET_CLI_TELEMETRY_OPTOUT": "1",
        "DOTNET_NOLOGO": "1",
        "COMPOSER_NO_INTERACTION": "1",
        "XDG_RUNTIME_DIR": str(tmp_path),
        "XDG_DATA_HOME": str(tmp_path),
    }
    subprocess.run(["bash", "-ec", scripts[0]], cwd=tmp_path, env=env, check=True, timeout=240)
    relative_root = "stock-lab" if stack == "spring-boot" else "StockLab"
    project = tmp_path / relative_root
    files = {
        "csharp": "Program.cs", "php": "routes/web.php",
        "xml": "pom.xml", "java": "src/main/java/example/StockLab.java",
    }
    for language, source in code:
        if language in files:
            (project / files[language]).write_text(source, encoding="utf-8")

    with (
        (tmp_path / "startup.log").open("w+", encoding="utf-8") as log,
        subprocess.Popen(
            ["bash", "-ec", scripts[1]], cwd=project, env=env, stdout=log,
            stderr=subprocess.STDOUT, start_new_session=True,
        ) as app,
    ):
        try:
            for _ in range(240):
                if app.poll() is not None:
                    break
                try:
                    if _request(port, "/health") == (200, {"status": "ok"}):
                        break
                except (OSError, http.client.HTTPException):
                    pass
                time.sleep(0.5)
            log.seek(0)
            assert app.poll() is None, log.read()
            assert _request(port, "/health") == (200, {"status": "ok"})
            assert _request(port, "/api/stock/demo") == (200, {"sku": "demo", "available": 3})
            assert _request(port, "/api/stock/abcdefghijklmnopqrstuvwxyz") == (400, {"error": "invalid_sku"})
            assert _request(port, "/api/stock/missing") == (404, {"error": "not_found"})
        finally:
            with contextlib.suppress(ProcessLookupError):
                os.killpg(app.pid, signal.SIGTERM)
