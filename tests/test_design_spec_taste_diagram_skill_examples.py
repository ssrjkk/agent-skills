"""Execute the design skill fixtures (browser and Mermaid checks are opt-in)."""
from __future__ import annotations

import os
import re
import shlex
import subprocess
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

import pytest

SKILLS = Path(__file__).resolve().parents[1] / ".claude/skills/design"
FENCE = re.compile(r"(?m)^\x60\x60\x60(\w+)\n([\s\S]*?)^\x60\x60\x60$")


def _examples(skill: str, language: str) -> list[str]:
    paths = (SKILLS / skill / "SKILL.md", SKILLS / skill / "SKILL.ru.md")
    both = [FENCE.findall(path.read_text(encoding="utf-8")) for path in paths]
    assert both[0] == both[1]
    return [source for lang, source in both[0] if lang == language]


def test_design_spec_structure_example(tmp_path: Path) -> None:
    [spec] = _examples("design-spec-md", "markdown")
    [checker] = _examples("design-spec-md", "python")
    (tmp_path / "check_spec.py").write_text(checker, encoding="utf-8")
    spec_file = tmp_path / "design-spec.md"
    cmd = (sys.executable, "check_spec.py", "design-spec.md")
    for candidate, expected in (
        (spec, "Structure OK"),
        (spec.replace("## States", "## Renamed"), "Missing headings: States"),
        (spec.replace("S2:", "S1:"), "Expected exactly one checkbox"),
        (spec.replace("- [ ] S3:", "- S3:"), "Expected exactly one checkbox"),
    ):
        spec_file.write_text(candidate, encoding="utf-8")
        result = subprocess.run(cmd, cwd=tmp_path, capture_output=True, text=True, timeout=15, check=False)
        if expected == "Structure OK":
            assert result.returncode == 0 and result.stdout.strip() == expected
        else:
            assert result.returncode != 0 and expected in result.stderr


def _luminance(rgb: str) -> float:
    channels = [int(n) / 255 for n in re.findall(r"\d+", rgb)]
    assert len(channels) == 3, rgb
    linear = [x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in channels]
    return sum(x * w for x, w in zip(linear, (0.2126, 0.7152, 0.0722), strict=True))


def _contrast(a: str, b: str) -> float:
    low, high = sorted((_luminance(a), _luminance(b)))
    return (high + 0.05) / (low + 0.05)


def test_design_taste_browser_example(tmp_path: Path) -> None:
    [source] = _examples("design-taste-direction", "html")
    if os.environ.get("RUN_DESIGN_TASTE_SKILL") != "1":
        pytest.skip("Set RUN_DESIGN_TASTE_SKILL=1 and SKILL_CHROMIUM for the local browser check")
    from playwright.sync_api import sync_playwright

    html = tmp_path / "field-ledger.html"
    html.write_text(source, encoding="utf-8")
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(executable_path=os.environ["SKILL_CHROMIUM"])
        try:
            for width in (320, 1024):
                page = browser.new_page(viewport={"width": width, "height": 720})
                page.goto(html.as_uri())
                assert page.get_by_role("heading", name="Field Ledger").count() == 1
                assert page.locator("[lang=ru]").is_visible()
                summary = page.locator("summary", has_text="Open specimen 04")
                box = summary.bounding_box()
                assert box is not None and box["height"] >= 44
                page.keyboard.press("Tab")
                assert summary.evaluate("el => el === document.activeElement && el.matches(':focus-visible')")
                ink, surface, text, canvas, focus, style = summary.evaluate(
                    """el => {
                      const root = getComputedStyle(document.documentElement);
                      const label = getComputedStyle(el);
                      return [label.color, getComputedStyle(el.parentElement).backgroundColor,
                              root.color, root.backgroundColor, label.outlineColor, label.outlineStyle];
                    }"""
                )
                assert _contrast(ink, surface) >= 4.5
                assert _contrast(text, canvas) >= 4.5
                assert style == "solid" and _contrast(focus, canvas) >= 3
                page.keyboard.press("Enter")
                assert page.get_by_text("River clay", exact=False).is_visible()
                assert page.evaluate("document.documentElement.scrollWidth === innerWidth")
                page.keyboard.press("Space")
                assert not page.get_by_text("River clay", exact=False).is_visible()
                page.close()
        finally:
            browser.close()


def test_diagram_as_code_cli_examples(tmp_path: Path) -> None:
    specs = _examples("diagram-as-code", "mermaid")
    [setup, commands] = _examples("diagram-as-code", "bash")
    if os.environ.get("RUN_DIAGRAM_CODE_SKILL") != "1":
        pytest.skip("Set RUN_DIAGRAM_CODE_SKILL=1 and SKILL_CHROMIUM for local Mermaid rendering")
    wrapper = tmp_path / "chromium"
    wrapper.write_text(
        '#!/bin/sh\nexec ' + shlex.quote(os.environ["SKILL_CHROMIUM"]) +
        ' --no-sandbox --disable-dev-shm-usage "$@"\n', encoding="utf-8",
    )
    wrapper.chmod(0o700)
    env = {
        **os.environ, "PUPPETEER_SKIP_DOWNLOAD": "1", "PUPPETEER_EXECUTABLE_PATH": str(wrapper),
        "npm_config_audit": "false", "npm_config_fund": "false",
    }
    subprocess.run(["bash", "-ec", setup], cwd=tmp_path, env=env, timeout=180, check=True)
    lab = tmp_path / "mermaid-review-lab"
    fixtures = (
        ("review", "Review lifecycle", ("Draft", "approve", "request changes")),
        ("request", "Submitting a draft", ("Author", "Queued", "Correct draft")),
    )
    for source, (stem, _, _) in zip(specs, fixtures, strict=True):
        (lab / (stem + ".mmd")).write_text(source, encoding="utf-8")
    subprocess.run(["bash", "-ec", commands], cwd=lab, env=env, timeout=180, check=True)
    ns = "{http://www.w3.org/2000/svg}"
    for stem, title, labels in fixtures:
        root = ET.parse(lab / (stem + ".svg")).getroot()
        assert root.tag == ns + "svg"
        assert root.findtext(ns + "title") == title
        assert root.findtext(ns + "desc")
        assert root.get("aria-labelledby") and root.get("aria-describedby")
        rendered_text = " ".join(root.itertext())
        assert all(label in rendered_text for label in labels)

