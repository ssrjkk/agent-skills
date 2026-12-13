"""Replay the bilingual design skill examples in a real browser.

Set DESIGN_SKILL_PLAYWRIGHT to a Python executable with Playwright installed.
Set DESIGN_SKILL_CHROMIUM to use a custom Chromium executable (optional).
"""

import os
import re
import subprocess
from pathlib import Path

import pytest

SKILLS = Path(__file__).resolve().parents[1] / ".claude" / "skills" / "design"
BROWSER_CHECK = r"""
import os
import re
import runpy
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

skill = sys.argv[1]

def focus_style(locator):
    return locator.evaluate(
        "(el) => getComputedStyle(el).outlineStyle !== 'none' && "
        "parseFloat(getComputedStyle(el).outlineWidth) >= 3"
    )

def hex_color(color):
    match = re.fullmatch(r"rgb\((\d+), (\d+), (\d+)\)", color)
    assert match, color
    return "#" + "".join(f"{int(value):02x}" for value in match.groups())

def check_landing(page):
    page.keyboard.press("Tab")
    assert page.locator(".skip:focus").count() == 1 and focus_style(page.locator(".skip"))
    page.keyboard.press("Enter")
    assert page.evaluate("location.hash") == "#main"
    assert page.locator("#main:focus").count() == 1
    page.keyboard.press("Tab")
    assert page.locator(".cta:focus").count() == 1 and focus_style(page.locator(".cta"))
    page.keyboard.press("Enter")
    assert page.evaluate("location.hash") == "#checklist"
    page.locator("summary").focus()
    page.keyboard.press("Space")
    assert page.locator("details[open] p").is_visible()
    page.keyboard.press("Enter")
    assert not page.locator("details p").is_visible()

def check_polish(page, width):
    a, b = page.locator(".card a").all()
    first, second = (link.bounding_box() for link in (a, b))
    if width == 1280:
        assert abs(first["y"] + first["height"] - second["y"] - second["height"]) < 1
    else:
        assert second["y"] > first["y"] + first["height"]
    a.hover()
    assert a.bounding_box() == first
    page.keyboard.press("Tab")
    assert page.locator(".card a:focus").count() == 1 and focus_style(a)
    page.keyboard.press("Tab")
    assert b.evaluate("(el) => el === document.activeElement") and focus_style(b)
    page.keyboard.press("Shift+Tab")
    assert a.evaluate("(el) => el === document.activeElement")

def check_system(page):
    contrast = runpy.run_path("contrast.py")["contrast"]
    body = page.locator("body").evaluate("(el) => [getComputedStyle(el).color, getComputedStyle(el).backgroundColor]")
    button = page.locator("#run")
    palette = button.evaluate(
        "(el) => [getComputedStyle(el).color, getComputedStyle(el).backgroundColor]"
    )
    assert contrast(*map(hex_color, body)) >= 4.5
    assert contrast(*map(hex_color, palette)) >= 4.5
    size = button.bounding_box()
    assert size["width"] >= 44 and size["height"] >= 44
    page.keyboard.press("Tab")
    assert focus_style(button) and page.locator("#run:focus").count() == 1
    focus = button.evaluate("(el) => getComputedStyle(el).outlineColor")
    assert contrast(hex_color(focus), hex_color(body[1])) >= 3
    assert not page.locator("#status").text_content()
    page.keyboard.press("Enter")
    assert page.locator("#status").text_content().strip()
    assert page.locator("#export").is_disabled()
    page.keyboard.press("Tab")
    assert page.locator("#export:focus").count() == 0

with sync_playwright() as driver:
    browser = driver.chromium.launch(executable_path=os.getenv("DESIGN_SKILL_CHROMIUM"))
    print(browser.version, skill)
    for width in (320, 1280):
        for theme in (("light", "dark") if skill == "ui-ux-system-pro" else ("light",)):
            page = browser.new_page(viewport={"width": width, "height": 800}, color_scheme=theme)
            page.goto(Path("index.html").resolve().as_uri())
            assert page.evaluate("document.documentElement.scrollWidth === innerWidth"), width
            if skill == "landing-page-pro":
                check_landing(page)
            elif skill == "ui-polish-audit":
                check_polish(page, width)
            else:
                assert page.evaluate("getComputedStyle(document.documentElement).colorScheme") == theme
                check_system(page)
            print(width, theme, "passed")
            page.close()
    browser.close()
"""


def _fenced(markdown: str, language: str) -> str:
    match = re.search(rf"```{language}\n(.*?)\n```", markdown, re.S)
    assert match is not None, language
    return match[1] + "\n"


@pytest.mark.parametrize("skill", ["landing-page-pro", "ui-polish-audit", "ui-ux-system-pro"])
@pytest.mark.parametrize("file", ["SKILL.md", "SKILL.ru.md"])
def test_documented_design_browser_examples(tmp_path: Path, skill: str, file: str) -> None:
    python = os.getenv("DESIGN_SKILL_PLAYWRIGHT")
    if not python:
        pytest.skip("set DESIGN_SKILL_PLAYWRIGHT to a Python executable with Playwright")
    markdown = (SKILLS / skill / file).read_text(encoding="utf-8")
    (tmp_path / "index.html").write_text(_fenced(markdown, "html"), encoding="utf-8")
    (tmp_path / "demo.css").write_text(_fenced(markdown, "css"), encoding="utf-8")
    if skill == "ui-ux-system-pro":
        (tmp_path / "contrast.py").write_text(_fenced(markdown, "python"), encoding="utf-8")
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
