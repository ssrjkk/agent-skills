"""Execute the plain-language linter on the before/after drafts and on custom input."""

from __future__ import annotations

import re
import runpy
import subprocess
import sys
from pathlib import Path

SKILL = Path(__file__).resolve().parents[1] / ".claude/skills/communications/plain-language"
FENCE = re.compile(r"(?m)^\x60\x60\x60(\w+)\n([\s\S]*?)^\x60\x60\x60$")


def _fences(edition: str) -> list[tuple[str, str]]:
    return FENCE.findall((SKILL / edition).read_text(encoding="utf-8"))


def _blocks() -> dict[str, str | list[str]]:
    english = _fences("SKILL.md")
    texts = [source for language, source in english if language == "text"]
    return {
        "before": texts[0],
        "python": next(source for language, source in english if language == "python"),
        "after": texts[1],
        "rules": texts[2],
    }


def test_both_editions_share_identical_code_blocks() -> None:
    english = _fences("SKILL.md")
    assert english == _fences("SKILL.ru.md")
    assert [language for language, _ in english] == ["text", "python", "text", "text"]


def test_linter_flags_the_first_draft_and_passes_the_edited_draft(tmp_path: Path) -> None:
    blocks = _blocks()
    script = tmp_path / "plain_language.py"
    script.write_text(str(blocks["python"]), encoding="utf-8")

    def run(name: str, text: str) -> subprocess.CompletedProcess[str]:
        source = tmp_path / name
        source.write_text(text, encoding="utf-8")
        return subprocess.run([sys.executable, str(script), str(source)], capture_output=True, text=True, timeout=30, check=False)

    before = run("before.txt", str(blocks["before"]))
    assert before.returncode == 1 and before.stderr == ""
    assert "sentence-length 27 words (max 25)" in before.stdout
    assert "passive-voice" in before.stdout and "nominalization" in before.stdout
    assert "ambiguous-should" in before.stdout and "vague-word" in before.stdout
    assert len(before.stdout.strip().splitlines()) == 6

    after = run("after.txt", str(blocks["after"]))
    assert after.returncode == 0 and after.stdout.strip() == "Plain language OK"


def test_lint_function_honours_a_stricter_word_limit(tmp_path: Path) -> None:
    script = tmp_path / "plain_language.py"
    script.write_text(str(_blocks()["python"]), encoding="utf-8")
    lint = runpy.run_path(str(script))["lint"]
    sentence = "The editor saves the draft and the reviewer opens the page after the writer finishes the final sentence before the release at noon."
    assert lint(sentence) == []
    strict = lint(sentence, max_words=20)
    assert len(strict) == 1 and strict[0].startswith("1: sentence-length 23 words (max 20)")
    assert any("passive-voice" in issue for issue in lint("Drafts are deleted after 30 days."))
    assert any("nominalization" in issue for issue in lint("Please make a selection before you leave."))
    assert any("ambiguous-should" in issue for issue in lint("You should press Save."))
    assert any("vague-word" in issue for issue in lint("Use the appropriate template, etc."))
    assert lint("Press Save. Then close the dialog.") == []


def test_rule_summary_names_every_rule() -> None:
    rules = str(_blocks()["rules"])
    for rule in ("sentence-length", "passive-voice", "nominalization", "vague-word", "ambiguous-should"):
        assert rule in rules, rule
    assert "not a judge of meaning" in rules
