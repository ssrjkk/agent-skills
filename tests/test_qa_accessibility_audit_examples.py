"""Execute the accessibility-audit static linter on the specimen and on broken pages."""

from __future__ import annotations

import re
import runpy
import subprocess
import sys
from pathlib import Path

SKILL = Path(__file__).resolve().parents[1] / ".claude/skills/qa/accessibility-audit"
FENCE = re.compile(r"(?m)^\x60\x60\x60(\w+)\n([\s\S]*?)^\x60\x60\x60$")


def _fences(edition: str) -> list[tuple[str, str]]:
    return FENCE.findall((SKILL / edition).read_text(encoding="utf-8"))


def _blocks() -> dict[str, str]:
    english = _fences("SKILL.md")
    return {"text1": english[0][1], "python": english[1][1], "html": english[2][1], "text2": english[3][1]}


def _load(tmp_path: Path):
    script = tmp_path / "a11y_lint.py"
    script.write_text(_blocks()["python"], encoding="utf-8")
    return script, runpy.run_path(str(script))["audit"]


def test_both_editions_share_identical_code_blocks() -> None:
    english = _fences("SKILL.md")
    assert english == _fences("SKILL.ru.md")
    assert [language for language, _ in english] == ["text", "python", "html", "text"]


def test_linter_passes_the_specimen_and_cli_reports_clean_result(tmp_path: Path) -> None:
    script, audit = _load(tmp_path)
    blocks = _blocks()
    assert audit(blocks["html"]) == []
    page = tmp_path / "index.html"
    page.write_text(blocks["html"], encoding="utf-8")
    run = subprocess.run([sys.executable, str(script), str(page)], capture_output=True, text=True, timeout=30, check=False)
    assert run.returncode == 0 and run.stdout.strip() == "Static audit OK; manual keyboard, zoom and screen-reader passes still required"
    page.write_text(blocks["html"].replace('<html lang="en">', "<html>"), encoding="utf-8")
    broken = subprocess.run([sys.executable, str(script), str(page)], capture_output=True, text=True, timeout=30, check=False)
    assert broken.returncode == 1 and "html-lang" in broken.stdout


def test_linter_catches_missing_names_structure_and_tabindex(tmp_path: Path) -> None:
    _, audit = _load(tmp_path)
    page = "<html><head><title>Broken</title></head><body><h1>One</h1><h3>Jump</h3><h1>Two</h1>" \
           "<button></button><input id='q'><a href='/next'></a><div tabindex='3'></div><img src='x.png'></body></html>"
    issues = "\n".join(audit(page))
    for expected in (
        "html-lang", "found 2", "heading-skip h1 to h3", "button> has no accessible name", "input-label",
        "a> has no accessible name", "tabindex", "img-alt", "skip-link",
    ):
        assert expected in issues, (expected, issues)
    ordered = audit("<html lang='en'><head><title>t</title></head><body><a href='#main'>Skip</a><h2>First is not h1</h2><h1>Late</h1></body></html>")
    assert any("the first heading must be <h1>" in issue for issue in ordered)
    missing_title = audit("<html lang='en'><head></head><body><a href='#main'>Skip</a><h1>Ok</h1></body></html>")
    assert missing_title == ["1: title <title> is missing"]


def test_specimen_keeps_landmarks_skip_link_labels_table_and_focus_styles() -> None:
    html, text1, text2 = _blocks()["html"], _blocks()["text1"], _blocks()["text2"]
    for hook in (
        'class="skip" href="#main"', '<header>', '<nav aria-label="Primary">', '<main id="main" tabindex="-1">', "<footer>",
        '<label for="email">Reminder email</label>', 'autocomplete="email"', 'inputmode="email"', 'aria-describedby="email_hint"',
        "<caption>Loans due in December 2026</caption>", 'scope="col"', 'scope="row"', 'aria-label="Renew The Quiet Channel"',
        'aria-hidden="true"', "alt=\"Gold member\"", ":focus-visible { outline: 3px solid #1646a0; outline-offset: 2px; }",
    ):
        assert hook in html, hook
    for criterion in ("2.4.11", "2.5.7", "2.5.8", "3.2.6", "3.3.7", "3.3.8"):
        assert criterion in text2, criterion
    for needle in ("Focus Not Obscured", "Dragging Movements", "Target Size", "Consistent Help", "Redundant Entry", "Accessible Authentication"):
        assert needle in text2, needle
    for step in ("Keyboard only", "200 % zoom", "Screen reader", "Contrast", "reduced motion"):
        assert step in text1, step
