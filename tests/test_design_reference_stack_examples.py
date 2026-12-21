"""Execute the reference-stack ledger example and check its routing tables stay complete."""

from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path

import pytest

SKILLS = Path(__file__).resolve().parents[1] / ".claude/skills/design/design-reference-stack"
FENCE = re.compile(r"(?m)^\x60\x60\x60(\w+)\n([\s\S]*?)^\x60\x60\x60$")
GALLERIES = (
    "https://motionsites.ai/",
    "https://www.navbar.gallery/",
    "https://www.footer.design/",
    "https://www.cta.gallery/",
    "https://404s.design/",
    "https://www.unsection.com/",
    "https://bentogrids.com/",
    "https://60fps.design/",
)


def _examples() -> list[tuple[str, str]]:
    return FENCE.findall((SKILLS / "SKILL.md").read_text(encoding="utf-8"))


def _bodies() -> tuple[str, str]:
    bodies = []
    for name in ("SKILL.md", "SKILL.ru.md"):
        parts = re.split(r"^---\s*$", (SKILLS / name).read_text(encoding="utf-8"), maxsplit=2, flags=re.MULTILINE)
        assert len(parts) == 3, name
        bodies.append(parts[2])
    return bodies[0], bodies[1]


def test_both_editions_share_the_same_code_blocks() -> None:
    english = _examples()
    russian = FENCE.findall((SKILLS / "SKILL.ru.md").read_text(encoding="utf-8"))
    assert english == russian
    assert sorted(language for language, _ in english) == ["json", "python", "text", "text"]


def test_ledger_example_passes_and_rejects_incomplete_ledgers(tmp_path: Path) -> None:
    blocks = _examples()
    ledger = [source for language, source in blocks if language == "text"][1]
    checker = [source for language, source in blocks if language == "python"][0]
    (tmp_path / "check_ledger.py").write_text(checker, encoding="utf-8")
    command = (sys.executable, "check_ledger.py", "ledger.txt")

    def run(text: str) -> subprocess.CompletedProcess[str]:
        (tmp_path / "ledger.txt").write_text(text, encoding="utf-8")
        return subprocess.run(command, cwd=tmp_path, capture_output=True, text=True, timeout=15, check=False)

    ok = run(ledger)
    assert ok.returncode == 0 and ok.stdout.strip() == "Ledger OK"
    for field in ("borrow", "replace", "own", "checkers"):
        broken = run("\n".join(line for line in ledger.splitlines() if not line.startswith(field + ":")))
        assert broken.returncode == 1 and f"missing or empty: {field}" in broken.stdout
    blank = run(ledger.replace("own: ", "own:   \n# ", 1))
    assert blank.returncode == 1 and "missing or empty: own" in blank.stdout


def test_gallery_table_lists_every_gallery_in_both_languages() -> None:
    english, russian = _bodies()
    for body in (english, russian):
        for url in GALLERIES:
            assert body.count(f"]({url})") >= 2, url


@pytest.mark.parametrize(
    "url",
    [
        "https://github.com/pbakaus/impeccable",
        "https://github.com/Leonxlnx/taste-skill",
        "https://github.com/emilkowalski/skills",
        "https://github.com/jakubkrehel/make-interfaces-feel-better",
        "https://github.com/vercel-labs/agent-skills",
        "https://github.com/plugin87/ux-ui-agent-skills",
        "https://github.com/Community-Access/accessibility-agents",
    ],
)
def test_core_routing_links_stay_in_both_languages(url: str) -> None:
    english, russian = _bodies()
    assert f"]({url})" in english and f"]({url})" in russian
