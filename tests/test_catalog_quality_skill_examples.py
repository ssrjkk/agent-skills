"""Opt-in smoke checks of the exact bilingual catalog and site-quality snippets.

Set CATALOG_QUALITY_SKILL_TESTS=1 and install Pillow in the pytest Python
environment. For the browser checks, also set CATALOG_QUALITY_NODE_MODULES
to the absolute path containing playwright-core, and set
CATALOG_QUALITY_CHROMIUM to a compatible Chromium executable.
"""

import functools
import json
import os
import re
import subprocess
import sys
import threading
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1] / ".claude/skills/frontend"
EXAMPLE = re.compile(r"<!-- catalog-quality-smoke -->\n```\w+\n(.*?)\n```", re.S)
pytestmark = pytest.mark.skipif(
    os.environ.get("CATALOG_QUALITY_SKILL_TESTS") != "1",
    reason="set CATALOG_QUALITY_SKILL_TESTS=1 to run documentation examples",
)
BROWSER = """
import assert from 'node:assert/strict';
import { chromium } from 'playwright-core';

const browser = await chromium.launch({ executablePath: process.argv[3] });
try {
  for (const width of [320, 768, 1280]) {
    const page = await browser.newPage({ viewport: { width, height: 900 } });
    let release;
    const delay = new Promise((resolve) => { release = resolve; });
    const errors = [];
    await page.route('**/*', async (route) => {
      const url = route.request().url();
      if (!url.startsWith(process.argv[2])) return route.abort();
      if (url.endsWith('product.svg')) await delay;
      return route.continue();
    });
    page.on('pageerror', (error) => errors.push(error.message));
    const cards = page.locator('article');
    const geometry = () => cards.evaluateAll((nodes) =>
      nodes.map((node) => node.getBoundingClientRect().toJSON()));
    await page.goto(process.argv[2], { waitUntil: 'domcontentloaded' });
    await cards.first().waitFor();
    const before = await geometry();
    release();
    await page.waitForFunction(() => document.querySelector('img').naturalWidth > 0);
    assert.deepEqual(await geometry(), before);
    const overflow = await page.evaluate(() =>
      document.documentElement.scrollWidth > document.documentElement.clientWidth);
    assert.equal(overflow, false);
    assert.equal(await page.locator('#count').textContent(), '9');
    const button = page.getByRole('button', { name: 'Add watch' });
    await button.focus();
    await page.keyboard.press('Enter');
    assert.equal(await page.locator('#count').textContent(), '10');
    assert.equal(await button.evaluate((node) => node === document.activeElement), true);
    assert.deepEqual(await geometry(), before);
    assert.deepEqual(errors, []);
    await page.close();
  }
} finally {
  await browser.close();
}
"""


def _extract(skill: str, suffix: str) -> tuple[str, str]:
    contents = (ROOT / skill / f"SKILL{suffix}.md").read_text(encoding="utf-8")
    matches = EXAMPLE.findall(contents)
    assert len(matches) == 1
    return matches[0], contents


def _run(tmp: Path, *args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(args, cwd=tmp, capture_output=True, text=True, check=False, timeout=40)


def _python(tmp: Path, *args: str) -> subprocess.CompletedProcess[str]:
    return _run(tmp, sys.executable, *args)


@pytest.mark.parametrize("suffix", ["", ".ru"])
def test_catalog_image_audit_example(tmp_path: Path, suffix: str) -> None:
    code, _ = _extract("catalog-photo-mapper", suffix)
    (tmp_path / "audit.py").write_text(code, encoding="utf-8")
    assets = tmp_path / "images"
    assets.mkdir()
    generated = _python(
        tmp_path,
        "-c",
        "from PIL import Image; Image.new('RGB',(16,16),'blue').save('images/a.png'); "
        "Image.new('RGB',(16,15),'red').save('images/rectangle.png')",
    )
    assert generated.returncode == 0, generated.stderr
    (assets / "renamed.png").write_bytes((assets / "a.png").read_bytes())
    (assets / "broken.png").write_text("not an image", encoding="utf-8")
    row = {"sku": "A", "brand": "Blue", "category": "watch", "image": "a.png"}
    catalog = tmp_path / "catalog.json"
    catalog.write_text(json.dumps([row]), encoding="utf-8")
    clean = _python(tmp_path, "audit.py", "images", "catalog.json")
    assert clean.returncode == 0 and clean.stdout.strip() == "OK", clean.stderr
    bad_rows = [
        row,
        {**row, "sku": "B", "brand": "Red", "image": "renamed.png"},
        {**row, "sku": "C", "image": "rectangle.png"},
        {**row, "sku": "D", "image": "broken.png"},
        {**row, "sku": "E", "image": "missing.png"},
        {**row, "sku": "F", "image": "../catalog.json"},
        row,
    ]
    catalog.write_text(json.dumps(bad_rows), encoding="utf-8")
    rejected = _python(tmp_path, "audit.py", "images", "catalog.json")
    assert rejected.returncode == 1
    assert "shared image bytes" in rejected.stdout
    assert "C: not square: 16x15" in rejected.stdout
    assert "D: unreadable image" in rejected.stdout
    assert "E: image missing" in rejected.stdout
    assert "F: image missing or outside catalog" in rejected.stdout
    assert "duplicate SKU: 'A'" in rejected.stdout


@pytest.mark.parametrize("suffix", ["", ".ru"])
def test_initial_html_seo_audit_example(tmp_path: Path, suffix: str) -> None:
    code, contents = _extract("vibe-seo-audit", suffix)
    (tmp_path / "audit.py").write_text(code, encoding="utf-8")
    fixture = re.search(r"cat > page\.html <<'HTML'\n(.*?)\nHTML", contents, re.S)
    assert fixture
    page = tmp_path / "page.html"
    page.write_text(fixture[1], encoding="utf-8")
    clean = _python(tmp_path, "audit.py", "page.html")
    assert clean.returncode == 0 and clean.stdout.strip() == "OK", clean.stderr
    page.write_text(
        "<title> </title><main><script>ignore()</script>"
        "<template><template>inner</template>outer</template></main>"
        "<META content=' ' NAME='DESCRIPTION'><meta name='description' content='duplicate'>"
        "<meta content='/share.png' property='og:image'>",
        encoding="utf-8",
    )
    rejected = _python(tmp_path, "audit.py", "page.html")
    assert rejected.returncode == 1
    assert rejected.stdout.splitlines() == [
        "missing title text",
        "missing main text in initial HTML",
        "expected one nonempty description",
        "first og:image must be an absolute HTTPS URL",
    ]


@pytest.mark.parametrize("suffix", ["", ".ru"])
def test_storefront_geometry_example(tmp_path: Path, suffix: str) -> None:
    modules = os.environ.get("CATALOG_QUALITY_NODE_MODULES")
    chromium = os.environ.get("CATALOG_QUALITY_CHROMIUM")
    if not modules or not chromium:
        pytest.skip("set CATALOG_QUALITY_NODE_MODULES and CATALOG_QUALITY_CHROMIUM")
    code, contents = _extract("vibe-shop-normalizer", suffix)
    public = tmp_path / "public"
    public.mkdir()
    (public / "index.html").write_text(code, encoding="utf-8")
    fixture = re.search(r"cat > product\.svg <<'SVG'\n(.*?)\nSVG", contents, re.S)
    assert fixture
    (public / "product.svg").write_text(fixture[1], encoding="utf-8")
    (tmp_path / "node_modules").symlink_to(Path(modules).resolve(), target_is_directory=True)
    (tmp_path / "browser.mjs").write_text(BROWSER, encoding="utf-8")
    handler = functools.partial(SimpleHTTPRequestHandler, directory=str(public))
    with ThreadingHTTPServer(("127.0.0.1", 0), handler) as server:
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            result = _run(tmp_path, "node", "browser.mjs", f"http://127.0.0.1:{server.server_port}/", chromium)
            assert result.returncode == 0, result.stdout + result.stderr
        finally:
            server.shutdown()
            thread.join()
