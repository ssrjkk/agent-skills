"""Opt-in checks of React, Next.js, and TypeScript bilingual skill examples."""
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

SKILLS = Path(__file__).resolve().parents[1] / ".claude/skills/frontend"
FILES = {
    "react-19": ("index.html", "src.jsx"),
    "nextjs": ("app/layout.tsx", "app/page.tsx", "app/api/stock/[sku]/route.ts"),
    "typescript": ("tsconfig.json", "stock.ts"),
}
STACKS = (
    ("react-19", "react-action-lab", "RUN_REACT19_SKILL", 5174),
    ("nextjs", "next-stock-lab", "RUN_NEXTJS_SKILL", 5175),
    ("typescript", "ts-stock-lab", "RUN_TYPESCRIPT_SKILL", 0),
)

BROWSER_TEST = r"""
const assert = require("node:assert/strict");
const { chromium } = require("playwright-core");
(async () => {
  const browser = await chromium.launch({ executablePath: process.env.SKILL_CHROMIUM });
  try {
    const page = await browser.newPage();
    const errors = [];
    page.on("pageerror", (error) => errors.push(error.message));
    await page.goto("http://127.0.0.1:5174/");
    await page.getByRole("heading", { name: "Greeting lab" }).waitFor();
    const name = page.getByRole("textbox", { name: "Name" });
    await name.fill("   ");
    await page.getByRole("button", { name: "Greet" }).click();
    await page.getByRole("status").filter({ hasText: "Enter a name of 1–40 characters." }).waitFor();
    await page.getByText("Accepted: 0", { exact: true }).waitFor();
    await name.fill("Ada");
    await page.getByRole("button", { name: "Greet" }).click();
    assert(await page.getByRole("button", { name: "Submitting…" }).isDisabled());
    await page.getByRole("status").filter({ hasText: "Hello, Ada!" }).waitFor();
    await page.getByText("Accepted: 1", { exact: true }).waitFor();
    assert.equal(await name.inputValue(), "");
    assert.deepEqual(errors, []);
  } finally {
    await browser.close();
  }
})().catch((error) => { console.error(error); process.exitCode = 1; });
"""

TYPE_TEST = """
import assert from "node:assert/strict";
import { parseStock } from "./dist/stock.js";
assert.deepEqual(parseStock({ sku: "demo", available: 3 }), {
  ok: true, value: { sku: "demo", available: 3 },
});
for (const available of ["3", -1, NaN, 2.5, Infinity]) {
  assert.deepEqual(parseStock({ sku: "demo", available }), { ok: false, message: "Invalid stock data" });
}
"""


def _get(port: int, path: str) -> tuple[int, str]:
    conn = http.client.HTTPConnection("127.0.0.1", port, timeout=2)
    try:
        conn.request("GET", path)
        reply = conn.getresponse()
        return reply.status, reply.read().decode()
    finally:
        conn.close()


def _bash(code: str, path: Path, env: dict[str, str]) -> str:
    return subprocess.run(
        ["bash", "-ec", code], cwd=path, env=env, check=True,
        text=True, stdout=subprocess.PIPE, timeout=180,
    ).stdout


def _check_typescript(code: str, path: Path, env: dict[str, str]) -> None:
    assert _bash(code, path, env).strip() == "demo: 3"
    (path / "test.mjs").write_text(TYPE_TEST, encoding="utf-8")
    _bash("node test.mjs", path, env)
    source = path / "stock.ts"
    sample = source.read_text(encoding="utf-8")
    changed = sample.replace('available: 3 } as const', 'available: "3" } as const')
    assert changed != sample
    source.write_text(changed, encoding="utf-8")
    failed = subprocess.run(
        ["npx", "tsc", "--noEmit"], cwd=path, env=env, text=True,
        stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=60, check=False,
    )
    assert failed.returncode != 0 and "string" in failed.stdout and "number" in failed.stdout, failed.stdout


@pytest.mark.parametrize(("skill", "lab", "opt_in", "port"), STACKS)
def test_frontend_react_next_typescript(skill: str, lab: str, opt_in: str, port: int, tmp_path: Path) -> None:
    docs = [SKILLS / skill / name for name in ("SKILL.md", "SKILL.ru.md")]
    blocks = [
        re.findall(r"(?m)^\x60\x60\x60(\w+)\n([\s\S]*?)^\x60\x60\x60$", file.read_text(encoding="utf-8"))
        for file in docs
    ]
    assert blocks[0] == blocks[1]
    scripts = [body for lang, body in blocks[0] if lang == "bash"]
    code = [body for lang, body in blocks[0] if lang != "bash"]
    assert len(scripts) == 2 and len(code) == len(FILES[skill])
    if os.environ.get(opt_in) != "1":
        pytest.skip(f"Set {opt_in}=1 to install/run the documented example")
    env = {
        **os.environ, "NEXT_TELEMETRY_DISABLED": "1",
        "npm_config_audit": "false", "npm_config_fund": "false",
    }
    _bash(scripts[0], tmp_path, env)
    project = tmp_path / lab
    for name, body in zip(FILES[skill], code, strict=True):
        (project / name).write_text(body, encoding="utf-8")

    if skill == "typescript":
        _check_typescript(scripts[1], project, env)
        return
    if skill == "react-19":
        assert env.get("SKILL_CHROMIUM"), "Set SKILL_CHROMIUM to a Chromium executable"
        _bash("npm install --no-save playwright-core@1.66.0", project, env)
        (project / "check.cjs").write_text(BROWSER_TEST, encoding="utf-8")

    build, start = scripts[1].strip().splitlines()
    _bash(build, project, env)
    with (
        (tmp_path / "startup.log").open("w+", encoding="utf-8") as log,
        subprocess.Popen(
            ["bash", "-ec", start], cwd=project, env=env, stdout=log,
            stderr=subprocess.STDOUT, start_new_session=True,
        ) as app,
    ):
        try:
            for _ in range(120):
                if app.poll() is not None:
                    break
                try:
                    if _get(port, "/")[0] == 200:
                        break
                except (OSError, http.client.HTTPException):
                    pass
                time.sleep(0.25)
            log.seek(0)
            assert app.poll() is None, log.read()
            index_status, index = _get(port, "/")
            assert index_status == 200
            if skill == "react-19":
                _bash("node check.cjs", project, env)
            else:
                assert "<title>Inventory lab</title>" in index and "<h1>Inventory lab</h1>" in index
                fixtures = {
                    "demo": (200, {"sku": "demo", "available": 3}),
                    "ABC": (400, {"error": "invalid_sku"}),
                    "missing": (404, {"error": "not_found"}),
                }
                for sku, expected in fixtures.items():
                    status, body = _get(port, "/api/stock/" + sku)
                    assert (status, json.loads(body)) == expected
        finally:
            with contextlib.suppress(ProcessLookupError):
                os.killpg(app.pid, signal.SIGTERM)

