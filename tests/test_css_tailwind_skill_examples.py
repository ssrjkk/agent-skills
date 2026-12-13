"""Opt in with CSS_SKILL_PLAYWRIGHT and, for Tailwind, CSS_SKILL_NODE_MODULES.

CSS_SKILL_PLAYWRIGHT is the Python executable with Playwright installed.
CSS_SKILL_CHROMIUM optionally points at a custom Chromium executable.
CSS_SKILL_NODE_MODULES points to a directory containing the pinned CLI packages.
"""

import os
import re
import shutil
import subprocess
from pathlib import Path

import pytest

SKILLS = Path(__file__).resolve().parents[1] / ".claude" / "skills" / "frontend"

BROWSER_CHECK = """
import os
import sys
from pathlib import Path
from playwright.sync_api import sync_playwright

skill = sys.argv[1]
selector = ".card" if skill == "modern-css" else "section > .grid"
with sync_playwright() as browser_api:
    browser = browser_api.chromium.launch(executable_path=os.getenv("CSS_SKILL_CHROMIUM"))
    print(browser.version)
    try:
        for width, wanted in [(1100, [1, 2]), (320, [1, 1])]:
            page = browser.new_page(viewport={"width": width, "height": 800})
            page.goto(Path("index.html").resolve().as_uri())
            columns = page.locator(selector).evaluate_all(
                "(nodes) => nodes.map(n => getComputedStyle(n).gridTemplateColumns.split(' ').length)"
            )
            assert columns == wanted, (width, columns)
            assert page.evaluate("document.documentElement.scrollWidth === innerWidth")
            page.keyboard.press("Tab")
            assert page.locator("a").first.evaluate("(el) => el === document.activeElement")
            assert page.locator("a").first.evaluate(
                "(el) => getComputedStyle(el).outlineStyle !== 'none' "
                "&& parseFloat(getComputedStyle(el).outlineWidth) >= 2"
            )
            if skill == "tailwind-v4":
                assert page.locator("a").first.evaluate(
                    "(el) => getComputedStyle(el).backgroundColor"
                ) == "rgb(55, 48, 163)"
            print(width, columns)
            page.close()
    finally:
        browser.close()
"""


def _first_fence(markdown: str, language: str) -> str:
    pattern = rf"```{language}\n(.*?)\n```"
    match = re.search(pattern, markdown, re.S)
    assert match is not None, f"No fenced {language} example"
    return match[1] + "\n"


@pytest.mark.parametrize("file", ["SKILL.md", "SKILL.ru.md"])
@pytest.mark.parametrize("skill", ["modern-css", "tailwind-v4"])
def test_documented_css_browser_example(tmp_path: Path, file: str, skill: str) -> None:
    python = os.getenv("CSS_SKILL_PLAYWRIGHT")
    if not python:
        pytest.skip("set CSS_SKILL_PLAYWRIGHT to the Python executable with Playwright installed")
    markdown = (SKILLS / skill / file).read_text(encoding="utf-8")
    (tmp_path / "index.html").write_text(_first_fence(markdown, "html"), encoding="utf-8")
    css = _first_fence(markdown, "css")

    if skill == "modern-css":
        (tmp_path / "cards.css").write_text(css, encoding="utf-8")
    else:
        modules = os.getenv("CSS_SKILL_NODE_MODULES")
        if not modules:
            pytest.skip("set CSS_SKILL_NODE_MODULES to the pinned Tailwind 4.3.5 node_modules")
        node = shutil.which("node")
        assert node is not None
        (tmp_path / "node_modules").symlink_to(Path(modules).resolve(), target_is_directory=True)
        (tmp_path / "input.css").write_text(css, encoding="utf-8")
        (tmp_path / "ignored.html").write_text('<div class="rotate-123"></div>', encoding="utf-8")
        completed = subprocess.run(
            [
                node,
                "node_modules/@tailwindcss/cli/dist/index.mjs",
                "-i",
                "input.css",
                "-o",
                "output.css",
                "--minify",
            ],
            cwd=tmp_path,
            timeout=30,
            capture_output=True,
            text=True,
            check=False,
        )
        assert completed.returncode == 0, completed.stderr
        assert "tailwindcss v4.3.5" in completed.stderr
        output = (tmp_path / "output.css").read_text(encoding="utf-8")
        assert ".bg-brand" in output
        assert ".inset-shadow-sm" in output
        assert "@container cards" in output
        assert ".rotate-123" not in output

    run = subprocess.run(
        [python, "-c", BROWSER_CHECK, skill],
        cwd=tmp_path,
        timeout=45,
        check=False,
        capture_output=True,
        text=True,
    )
    assert run.returncode == 0, run.stdout + run.stderr
    print(run.stdout, end="")
