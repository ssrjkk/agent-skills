"""Execute the interface-motion token audit and check the specimen hooks."""

from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path

SKILL = Path(__file__).resolve().parents[1] / ".claude/skills/design/interface-motion"
FENCE = re.compile(r"(?m)^\x60\x60\x60(\w+)\n([\s\S]*?)^\x60\x60\x60$")


def _fences(edition: str) -> list[tuple[str, str]]:
    return FENCE.findall((SKILL / edition).read_text(encoding="utf-8"))


def _blocks() -> dict[str, str]:
    blocks = dict(_fences("SKILL.md"))
    assert sorted(blocks) == ["css", "html", "python", "text"]
    return blocks


def _run_audit(tmp_path: Path, tokens: str) -> subprocess.CompletedProcess[str]:
    script = tmp_path / "motion_audit.py"
    script.write_text(_blocks()["python"], encoding="utf-8")
    table = tmp_path / "motion_tokens.txt"
    table.write_text(tokens, encoding="utf-8")
    return subprocess.run([sys.executable, str(script), str(table)], capture_output=True, text=True, timeout=30, check=False)


def test_both_editions_share_identical_code_blocks() -> None:
    english = _fences("SKILL.md")
    assert english == _fences("SKILL.ru.md")
    assert len(english) >= 4


def test_motion_audit_prints_stylesheet_tokens_and_rejects_bad_curves(tmp_path: Path) -> None:
    blocks = _blocks()
    ok = _run_audit(tmp_path, blocks["text"])
    assert ok.returncode == 0 and ok.stderr == ""
    lines = ok.stdout.splitlines()
    assert lines[-1] == "Motion tokens OK"
    printed = lines[:-1]
    assert printed == [
        "--motion-press: 110ms cubic-bezier(0.2, 0.8, 0.2, 1);",
        "--motion-exit: 150ms cubic-bezier(0.4, 0, 1, 1);",
        "--motion-enter: 220ms cubic-bezier(0.2, 0.8, 0.2, 1);",
        "--motion-move: 280ms cubic-bezier(0.4, 0, 0.2, 1);",
    ]
    css = blocks["css"]
    assert all(line in css for line in printed)

    slow_exit = _run_audit(tmp_path, blocks["text"].replace("exit = 150ms", "exit = 260ms"))
    assert slow_exit.returncode == 1 and "exit: slower than enter" in slow_exit.stdout
    linear_enter = _run_audit(tmp_path, blocks["text"].replace("enter = 220ms | cubic-bezier(0.2, 0.8, 0.2, 1)", "enter = 220ms | linear"))
    assert linear_enter.returncode == 1 and "enter: linear easing blurs a state change" in linear_enter.stdout
    slow_press = _run_audit(tmp_path, blocks["text"].replace("press = 110ms", "press = 300ms"))
    assert slow_press.returncode == 1 and "press: 300ms outside 60-150ms for feedback" in slow_press.stdout
    bad_curve = _run_audit(tmp_path, blocks["text"].replace("cubic-bezier(0.4, 0, 0.2, 1)", "cubic-bezier(0.4, 1.6, 0.2, 1)"))
    assert bad_curve.returncode == 1 and "move: cubic-bezier needs four values in 0..1" in bad_curve.stdout


def test_specimen_keeps_origin_interruptible_popover_and_reduced_motion() -> None:
    blocks = _blocks()
    css = blocks["css"]
    for hook in (
        ".widget { position: relative; display: inline-block; }", "transform-origin: 1.5rem 0;", "@starting-style { .panel[data-open]",
        "allow-discrete", "@media (prefers-reduced-motion: reduce)", "@media (hover: hover)",
        "#bell:active { transform: scale(.97); }", "#bell:focus-visible", "--motion-press: 1ms linear;",
        ".panel[data-open] { display: block; opacity: 1; transform: none; }", ".panel:not([data-open])",
        "transition: opacity var(--motion-exit), transform var(--motion-exit), display var(--motion-exit) allow-discrete;",
    ):
        assert hook in css, hook
    html = blocks["html"]
    for hook in (
        '<link rel="stylesheet" href="motion.css">', 'class="panel" role="region" aria-label="Notifications"',
        'aria-expanded="false"', 'aria-controls="panel"', 'role="status"', 'panel.toggleAttribute("data-open", open)',
        'bell.setAttribute("aria-expanded", String(open))',
    ):
        assert hook in html, hook
