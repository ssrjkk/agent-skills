"""Replays exact EN/RU examples; language checks are not native UI validation."""
from __future__ import annotations

import os
import re
import shlex
import shutil
import subprocess
from pathlib import Path

import pytest

SKILLS = Path(__file__).resolve().parents[1] / ".claude/skills"
FENCE = re.compile(r"(?m)^\x60\x60\x60(\w+)\n([\s\S]*?)^\x60\x60\x60$")


def _posix_shell() -> str | None:
    """Return a shell that really runs; Windows ships a WSL stub that fails without a distro."""
    for shell in ("bash", "sh"):
        if shutil.which(shell) is None:
            continue
        try:
            probe = subprocess.run([shell, "-c", "exit 0"], capture_output=True, timeout=20, check=False)
        except (OSError, subprocess.SubprocessError):
            continue
        if probe.returncode == 0:
            return shell
    return None


def _examples(skill: str, language: str) -> list[str]:
    docs = [SKILLS / skill / name for name in ("SKILL.md", "SKILL.ru.md")]
    blocks = [FENCE.findall(path.read_text(encoding="utf-8")) for path in docs]
    assert blocks[0] == blocks[1]
    return [source for lang, source in blocks[0] if lang == language]


def _run(path: Path, *args: str) -> str:
    reply = subprocess.run(args, cwd=path, text=True, capture_output=True, check=False, timeout=60)
    assert reply.returncode == 0, reply.stdout + reply.stderr
    return reply.stdout


def test_expo_rn_pure_logic_example(tmp_path: Path) -> None:
    [source] = _examples("mobile/expo-rn", "javascript")
    [app] = _examples("mobile/expo-rn", "jsx")
    assert 'require("./counter.js")' in app and "setCount(increment)" in app
    if shutil.which("node") is None:
        pytest.skip("Node.js is needed for the pure Expo logic check")
    (tmp_path / "counter.js").write_text(source, encoding="utf-8")
    _, example = _examples("mobile/expo-rn", "bash")
    command = example.splitlines()[0]
    shell = _posix_shell()
    if shell is not None:
        _run(tmp_path, shell, "-ec", command)
    else:
        # No POSIX shell on this host: the documented check is a single `node -e '...'` command.
        parts = shlex.split(command, posix=True)
        assert parts[:2] == ["node", "-e"], command
        _run(tmp_path, *parts)
    _run(tmp_path, "node", "-e", """
      const { strictEqual } = require("node:assert");
      const { increment } = require("./counter.js");
      strictEqual(Array.from({length: 10}).reduce(increment, 0), 3);
    """)


def test_flutter_dart_logic_example(tmp_path: Path) -> None:
    source, app, widget_test = _examples("mobile/flutter", "dart")
    assert "increment(count)" in app and "caps count" in widget_test
    if os.environ.get("RUN_FLUTTER_DART_SKILL") != "1":
        pytest.skip("Set RUN_FLUTTER_DART_SKILL=1 with Dart on PATH for the pure Flutter logic check")
    (tmp_path / "counter.dart").write_text(source, encoding="utf-8")
    (tmp_path / "check.dart").write_text("""
import 'counter.dart';
void main() {
  if (increment(0) != 1 || increment(2) != 3 || increment(3) != 3) {
    throw StateError('unexpected transition');
  }
  print('Dart transition OK');
}
""", encoding="utf-8")
    assert _run(tmp_path, "dart", "check.dart").strip() == "Dart transition OK"


def test_kotlin_android_pure_jvm_example(tmp_path: Path) -> None:
    source, activity = _examples("mobile/kotlin-android", "kotlin")
    assert "increment(count)" in activity and "rememberSaveable" in activity
    if os.environ.get("RUN_KOTLIN_MOBILE_SKILL") != "1":
        pytest.skip("Set RUN_KOTLIN_MOBILE_SKILL=1 with Kotlin on PATH for the pure JVM check")
    (tmp_path / "Counter.kt").write_text(source, encoding="utf-8")
    (tmp_path / "Check.kt").write_text("""
package example.counter
fun main() {
    check(increment(0) == 1)
    check(increment(2) == 3)
    check(increment(3) == 3)
    println("Kotlin transition OK")
}
""", encoding="utf-8")
    _run(tmp_path, "kotlinc", "Counter.kt", "Check.kt", "-d", "counter.jar")
    assert _run(tmp_path, "kotlin", "-classpath", "counter.jar", "example.counter.CheckKt").strip() == (
        "Kotlin transition OK"
    )


def test_swift_ios_example_wiring() -> None:
    source, view = _examples("mobile/swift-ios", "swift")
    assert "func increment(_ count: Int) -> Int" in source
    assert "increment(count)" in view and '.disabled(count >= 3)' in view


def test_swift_ios_pure_language_example(tmp_path: Path) -> None:
    if os.environ.get("RUN_SWIFT_MOBILE_SKILL") != "1":
        pytest.skip("Set RUN_SWIFT_MOBILE_SKILL=1 with Swift on PATH for the pure Swift check")
    source, _ = _examples("mobile/swift-ios", "swift")
    (tmp_path / "Counter.swift").write_text(source, encoding="utf-8")
    (tmp_path / "main.swift").write_text("""
precondition(increment(0) == 1)
precondition(increment(2) == 3)
precondition(increment(3) == 3)
print("Swift transition OK")
""", encoding="utf-8")
    _run(tmp_path, "swiftc", "Counter.swift", "main.swift", "-o", "check")
    assert _run(tmp_path, "./check").strip() == "Swift transition OK"


def test_electron_ipc_fixture_in_node(tmp_path: Path) -> None:
    main, preload, renderer = _examples("desktop/electron", "javascript")
    [html] = _examples("desktop/electron", "html")
    for name, src in (("main.cjs", main), ("preload.cjs", preload), ("renderer.js", renderer), ("index.html", html)):
        (tmp_path / name).write_text(src, encoding="utf-8")
    if shutil.which("node") is None:
        pytest.skip("Node.js is required for the mocked IPC check")
    (tmp_path / "check.cjs").write_text("""
const assert = require("node:assert/strict");
const fs = require("node:fs");
const vm = require("node:vm");
const path = require("node:path");
const { pathToFileURL } = require("node:url");
const page = path.join(__dirname, "index.html");
const frame = { url: pathToFileURL(page).href };
(async () => {
  let options, handler, channel, api;
  const contents = { mainFrame: frame, setWindowOpenHandler: fn => {
    assert.equal(fn().action, "deny");
  }, on: (event, fn) => {
    assert.equal(event, "will-navigate");
    let stopped = false;
    fn({ preventDefault() { stopped = true; } });
    assert(stopped);
  } };
  const electron = {
    app: { whenReady: () => Promise.resolve(), on() {}, getVersion: () => "1.0.0" },
    BrowserWindow: class {
      constructor(opts) { options = opts; this.webContents = contents; }
      async loadFile(file) { assert.equal(file, page); }
    },
    ipcMain: { handle: (key, callback) => { channel = key; handler = callback; } },
    contextBridge: { exposeInMainWorld(key, value) { assert.equal(key, "lab"); api = value; } },
    ipcRenderer: { invoke(key) {
      assert.equal(key, channel);
      return Promise.resolve(handler({ sender: contents, senderFrame: frame }));
    } },
  };
  function load(name, extras = {}) {
    return vm.runInNewContext(fs.readFileSync(name, "utf8"), {
      __dirname, require: key => key === "electron" ? electron : require(key), ...extras,
    });
  }
  load("main.cjs");
  await Promise.resolve();
  assert.equal(options.webPreferences.sandbox, true);
  assert.equal(options.webPreferences.nodeIntegration, false);
  assert.equal(options.webPreferences.contextIsolation, true);
  assert.equal(options.webPreferences.preload, path.join(__dirname, "preload.cjs"));
  assert.equal(handler({ sender: contents, senderFrame: frame }), "1.0.0");
  load("preload.cjs");
  assert.deepEqual(Object.keys(api), ["getVersion"]);
  const label = {};
  await load("renderer.js", { window: { lab: api }, document: { querySelector: () => label } });
  assert.equal(label.textContent, "1.0.0");
  await load("renderer.js", {
    window: { lab: { getVersion: () => Promise.reject(Error("offline")) } },
    document: { querySelector: () => label },
  });
  assert.equal(label.textContent, "Unavailable");
  console.log("Mock IPC wiring OK");
})().catch((error) => { console.error(error); process.exitCode = 1; });
""", encoding="utf-8")
    assert _run(tmp_path, "node", "check.cjs").strip() == "Mock IPC wiring OK"


def test_frontend_slides_browser_and_pdf(tmp_path: Path) -> None:
    [html] = _examples("media/frontend-slides-code", "html")
    if os.environ.get("RUN_FRONTEND_SLIDES_SKILL") != "1":
        pytest.skip("Set RUN_FRONTEND_SLIDES_SKILL=1, SKILL_CHROMIUM, and install pdftotext")
    from playwright.sync_api import sync_playwright

    index = tmp_path / "index.html"
    index.write_text(html, encoding="utf-8")
    pdf = tmp_path / "deck.pdf"
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(executable_path=os.environ["SKILL_CHROMIUM"])
        try:
            page = browser.new_page(viewport={"width": 320, "height": 720})
            page.goto(index.as_uri() + "#bad-slide")
            assert page.get_by_role("heading", name="Produce one message").is_visible()
            assert page.evaluate("document.documentElement.scrollWidth === innerWidth")
            page.keyboard.press("ArrowRight")
            assert page.get_by_role("heading", name="Consume one message").is_visible()
            assert page.get_by_role("status").inner_text() == "Slide 2 of 2"
            page.get_by_role("button", name="Previous slide").focus()
            page.keyboard.press("Space")
            assert page.get_by_role("heading", name="Produce one message").is_visible()
            assert page.locator("#previous").evaluate("el => el === document.activeElement")
            page.goto(index.as_uri() + "#slide-2")
            assert page.get_by_role("heading", name="Consume one message").is_visible()
            page.pdf(path=pdf, prefer_css_page_size=True)
        finally:
            browser.close()
    printable = _run(tmp_path, "pdftotext", str(pdf), "-")
    pages = [s.strip() for s in printable.split("\f") if s.strip()]
    assert len(pages) == 2
    assert "Produce one message" in pages[0] and "Consume one message" in pages[1]
    assert "Previous slide" not in printable and "Next slide" not in printable
