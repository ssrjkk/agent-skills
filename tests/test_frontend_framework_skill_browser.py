"""Opt-in Angular, Vue and Svelte skill regression in a real browser.

Set FRONTEND_SKILL_NODE_MODULES to an absolute path containing the dependencies
below, and FRONTEND_SKILL_CHROMIUM to a Chromium executable. No downloads or
external requests are made by the tests.

    npm install @angular/cli@22 @angular/core@22 @angular/compiler@22 \
      @angular/compiler-cli@22 @angular/platform-browser@22 @angular/build@22 \
      @angular/common@22 rxjs@7 typescript@6 vue@3 vite @vitejs/plugin-vue \
      @sveltejs/vite-plugin-svelte svelte@5 playwright-core
"""

import functools
import os
import re
import subprocess
import threading
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
SNIPPET = re.compile(r"<!-- frontend-framework-smoke -->\n```\w+\n(.*?)\n```", re.S)

BROWSER_SCRIPT = """
import assert from 'node:assert/strict';
import { chromium } from 'playwright-core';

const browser = await chromium.launch({ executablePath: process.argv[3] });
try {
  const page = await browser.newPage();
  page.setDefaultTimeout(4000);
  const errors = [];
  await page.route('**/*', (route) => route.request().url().startsWith(process.argv[2])
    ? route.continue() : route.abort());
  page.on('pageerror', (error) => errors.push(error.message));
  await page.goto(process.argv[2]);
  const status = page.getByRole('status');
  await page.getByText('Remaining: 1', { exact: true }).waitFor();
  const open = page.getByRole('checkbox', { name: 'Write notes' });
  const done = page.getByRole('checkbox', { name: 'Review changes' });
  const filter = page.getByRole('checkbox', { name: 'Open only' });
  assert.equal(await open.isChecked(), false);
  assert.equal(await done.isChecked(), true);

  await filter.check();
  await done.waitFor({ state: 'hidden' });
  await filter.uncheck();
  assert.equal(await done.isChecked(), true);
  await filter.check();
  await open.click();
  await page.getByText('No matching tasks', { exact: true }).waitFor();
  assert.equal(await status.innerText(), 'Remaining: 0');
  await filter.uncheck();
  assert.equal(await open.isChecked(), true);
  assert.equal(await done.isChecked(), true);
  assert.deepEqual(errors, []);
} finally {
  await browser.close();
}
"""


def _node(cwd: Path, *args: str) -> None:
    env = {**os.environ, "NG_CLI_ANALYTICS": "false"}
    result = subprocess.run(
        ["node", *args],
        cwd=cwd,
        env=env,
        capture_output=True,
        text=True,
        check=False,
        timeout=120,
    )
    assert result.returncode == 0, result.stdout + result.stderr


def _angular_build(tmp_path: Path, modules: Path, source: str) -> Path:
    _node(
        tmp_path,
        str(modules / "@angular/cli/bin/ng.js"),
        "new",
        "task-board",
        "--defaults",
        "--routing=false",
        "--skip-git",
        "--skip-tests",
        "--skip-install",
        "--package-manager=npm",
    )
    app = tmp_path / "task-board"
    (app / "node_modules").symlink_to(modules, target_is_directory=True)
    (app / "src/main.ts").write_text(source, encoding="utf-8")
    _node(app, str(modules / "@angular/cli/bin/ng.js"), "build")
    return app / "dist/task-board/browser"


def _vite_build(tmp_path: Path, modules: Path, framework: str, source: str) -> Path:
    (tmp_path / "node_modules").symlink_to(modules, target_is_directory=True)
    (tmp_path / "index.html").write_text(
        '<!doctype html><html lang="en"><meta charset="utf-8"><title>Task board</title>'
        '<div id="app"></div><script type="module" src="/main.ts"></script></html>',
        encoding="utf-8",
    )
    if framework == "vue":
        extension = "vue"
        imports = "import vue from '@vitejs/plugin-vue';\nexport default { plugins: [vue()] };"
        mount = "import { createApp } from 'vue';\ncreateApp(App).mount('#app');"
    else:
        extension = "svelte"
        imports = (
            "import { svelte } from '@sveltejs/vite-plugin-svelte';\n"
            "export default { plugins: [svelte()] };"
        )
        mount = "import { mount } from 'svelte';\nmount(App, { target: document.querySelector('#app')! });"
    (tmp_path / f"App.{extension}").write_text(source, encoding="utf-8")
    (tmp_path / "vite.config.mjs").write_text(imports, encoding="utf-8")
    (tmp_path / "main.ts").write_text(f"import App from './App.{extension}';\n{mount}", encoding="utf-8")
    _node(tmp_path, str(modules / "vite/bin/vite.js"), "build")
    return tmp_path / "dist"


@pytest.mark.parametrize("framework", ["angular", "vue", "svelte"])
@pytest.mark.parametrize("suffix", ["", ".ru"])
def test_frontend_framework_browser_example(tmp_path: Path, framework: str, suffix: str) -> None:
    module_setting = os.environ.get("FRONTEND_SKILL_NODE_MODULES")
    chromium_setting = os.environ.get("FRONTEND_SKILL_CHROMIUM")
    if not module_setting or not chromium_setting:
        pytest.skip("set FRONTEND_SKILL_NODE_MODULES and FRONTEND_SKILL_CHROMIUM")
    modules = Path(module_setting).resolve()
    chromium = Path(chromium_setting).resolve()
    assert modules.is_dir() and chromium.is_file(), "check the opt-in dependency paths"
    document = ROOT / ".claude/skills/frontend" / framework / f"SKILL{suffix}.md"
    matches = SNIPPET.findall(document.read_text(encoding="utf-8"))
    assert len(matches) == 1, f"expected a single smoke example in {document.name}"
    if framework == "angular":
        output = _angular_build(tmp_path, modules, matches[0])
        (tmp_path / "node_modules").symlink_to(modules, target_is_directory=True)
    else:
        output = _vite_build(tmp_path, modules, framework, matches[0])
    (tmp_path / "browser.mjs").write_text(BROWSER_SCRIPT, encoding="utf-8")
    handler = functools.partial(SimpleHTTPRequestHandler, directory=str(output))
    with ThreadingHTTPServer(("127.0.0.1", 0), handler) as server:
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            _node(tmp_path, "browser.mjs", f"http://127.0.0.1:{server.server_port}/", str(chromium))
        finally:
            server.shutdown()
            thread.join()
