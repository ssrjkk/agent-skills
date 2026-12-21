"""Execute the design craft skill examples: UI states, forms, typography scale and dark mode tokens."""

from __future__ import annotations

import re
import runpy
import subprocess
import sys
from pathlib import Path

import pytest

SKILLS = Path(__file__).resolve().parents[1] / ".claude/skills/design"
CRAFT_SKILLS = ("ui-states-audit", "form-ux-audit", "typography-scale", "dark-mode-tokens")
FENCE = re.compile(r"(?m)^\x60\x60\x60(\w+)\n([\s\S]*?)^\x60\x60\x60$")
LIGHT_DARK = re.compile(r"--([a-z-]+):\s*light-dark\((\#[0-9a-f]{6}),\s*(\#[0-9a-f]{6})\);")


def _fences(skill: str, edition: str = "SKILL.md") -> list[tuple[str, str]]:
    return FENCE.findall((SKILLS / skill / edition).read_text(encoding="utf-8"))


def _block(skill: str, language: str) -> str:
    blocks = [source for lang, source in _fences(skill) if lang == language]
    assert blocks, f"{skill}: no {language} fence"
    return blocks[0]


def _texts(skill: str) -> list[str]:
    return [source for lang, source in _fences(skill) if lang == "text"]


@pytest.mark.parametrize("skill", CRAFT_SKILLS)
def test_both_editions_share_identical_code_blocks(skill: str) -> None:
    english = _fences(skill)
    russian = _fences(skill, "SKILL.ru.md")
    assert english == russian
    assert len(english) >= 4, skill


def test_ui_states_gate_accepts_the_filled_matrix_and_names_missing_states(tmp_path: Path) -> None:
    states_text, questions = _texts("ui-states-audit")
    assert "Never:" in questions
    gate = tmp_path / "state_gate.py"
    gate.write_text(_block("ui-states-audit", "python"), encoding="utf-8")
    matrix = tmp_path / "states.txt"
    command = (sys.executable, str(gate), str(matrix))

    def run(text: str) -> subprocess.CompletedProcess[str]:
        matrix.write_text(text, encoding="utf-8")
        return subprocess.run(command, capture_output=True, text=True, timeout=30, check=False)

    ok = run(states_text)
    assert ok.returncode == 0 and ok.stdout.strip() == "All states covered"
    dropped = run("\n".join(line for line in states_text.splitlines() if not line.startswith("offline")))
    assert dropped.returncode == 1 and "missing: offline" in dropped.stdout
    blank = run(states_text.replace("error = inline alert with reason + Retry, filters kept", "error = "))
    assert blank.returncode == 1 and "missing: error" in blank.stdout
    html = _block("ui-states-audit", "html")
    for state in ("loading", "refreshing", "empty_first_use", "empty_cleared", "no_results", "error", "offline", "partial", "success", "long_content"):
        assert f'data-state="{state}"' in html and f'value="{state}"' in html, state
    for hook in ('aria-busy', 'role="status"', 'role="alert"', 'aria-hidden="true"', "[hidden] { display: none !important; }", "min-block-size: 44px"):
        assert hook in html, hook


def test_form_ux_validator_and_field_audit(tmp_path: Path) -> None:
    module = tmp_path / "fields_example.py"
    module.write_text(_block("form-ux-audit", "python"), encoding="utf-8")
    example = runpy.run_path(str(module))
    assert example["audit_fields"]() == []
    bad_field = [{"name": "phone", "type": "tel", "autocomplete": "off", "label": "Phone"}]
    assert example["audit_fields"](bad_field) == ["phone: autocomplete should be tel"]
    assert example["audit_fields"]([{"name": "note", "type": "text", "autocomplete": "off", "label": "  "}]) == ["note: missing persistent label"]
    bad = example["validate"]({"full_name": "", "email": "name@", "seats": "9"})
    assert bad == {
        "full_name": "Enter the name for the badge.",
        "email": "Enter an email like name@company.com.",
        "seats": "Enter a whole number from 1 to 6.",
    }
    assert example["validate"]({"full_name": "Ada Lovelace", "email": "ada@example.org", "seats": "2"}) == {}
    assert example["validate"]({"full_name": "Ada", "email": "", "seats": "0"})["email"] == "Enter your work email so we can send the ticket."
    run = subprocess.run([sys.executable, str(module)], capture_output=True, text=True, timeout=30, check=False)
    assert run.returncode == 1 and "email: Enter an email like name@company.com." in run.stdout
    html = _block("form-ux-audit", "html")
    for hook in (
        "novalidate", 'autocomplete="name"', 'autocomplete="email"', 'autocomplete="off"', 'inputmode="numeric"',
        'aria-describedby="full_name_hint full_name_error"', 'role="alert"', 'tabindex="-1"', '<label for="full_name">',
        "aria-invalid", "aria-busy", 'role="status"', '"focusout"', '"input"', "summary.focus()", "submit.disabled = true",
    ):
        assert hook in html, hook


def test_typography_scale_generator_matches_stylesheet_and_audits(tmp_path: Path) -> None:
    module = tmp_path / "scale.py"
    module.write_text(_block("typography-scale", "python"), encoding="utf-8")
    run = subprocess.run([sys.executable, str(module)], capture_output=True, text=True, timeout=30, check=False)
    assert run.returncode == 0 and run.stderr == ""
    generated = [line for line in run.stdout.splitlines() if line.startswith("--text-")]
    css = _block("typography-scale", "css")
    declared = [line.strip() for line in css.splitlines() if line.strip().startswith("--text-")]
    assert generated == declared and len(generated) == 6 and run.stdout.splitlines()[-1] == "OK"
    example = runpy.run_path(str(module))
    assert callable(example["audit"]) and example["audit"]() == []
    assert example["size_at"]("display", 320) == 40 and example["size_at"]("display", 1280) == 72 and example["size_at"]("display", 2000) == 72
    assert example["size_at"]("body", 320) == 17 and example["size_at"]("small", 1280) == 15
    for width in (320, 768, 1280):
        sizes = [example["size_at"](step[0], width) for step in example["STEPS"]]
        assert sizes == sorted(sizes, reverse=True) and len(set(sizes)) == len(sizes)
    for hook in ("max-inline-size: var(--measure)", "text-wrap: balance", "text-wrap: pretty", "overflow-wrap: anywhere", "font-variant-numeric: tabular-nums", "clamp("):
        assert hook in css, hook
    html = _block("typography-scale", "html")
    assert '<link rel="stylesheet" href="scale.css">' in html and html.count("<h1>") == 1 and "<h3>" in html


def test_dark_mode_tokens_audit_and_css_pairs_agree(tmp_path: Path) -> None:
    module = tmp_path / "theme_check.py"
    module.write_text(_block("dark-mode-tokens", "python"), encoding="utf-8")
    run = subprocess.run([sys.executable, str(module)], capture_output=True, text=True, timeout=30, check=False)
    assert run.returncode == 0 and run.stdout.strip() == "All token pairs pass"
    example = runpy.run_path(str(module))
    themes = example["THEMES"]
    assert example["audit"](themes) == []
    broken = {"light": dict(themes["light"], ink="#d0d0d0"), "dark": dict(themes["dark"], **{"ink-muted": "#3a4350"})}
    problems = example["audit"](broken)
    assert any(problem.startswith("light: ink on surface is ") for problem in problems)
    assert any(problem.startswith("dark: ink-muted on surface-raised is ") for problem in problems)
    missing = {"light": {key: value for key, value in themes["light"].items() if key != "focus"}, "dark": themes["dark"]}
    assert "light: missing token focus" in example["audit"](missing)
    css = _block("dark-mode-tokens", "css")
    pairs = {name: (light, dark) for name, light, dark in LIGHT_DARK.findall(css)}
    assert set(pairs) == set(themes["light"]) == set(themes["dark"])
    for name, (light, dark) in pairs.items():
        assert (light, dark) == (themes["light"][name], themes["dark"][name]), name
    for hook in ("color-scheme: light dark;", ':root[data-theme="light"] { color-scheme: light; }', ':root[data-theme="dark"] { color-scheme: dark; }', "outline: 3px solid var(--focus)"):
        assert hook in css, hook
    html = _block("dark-mode-tokens", "html")
    head = html.split("</head>", 1)[0]
    assert '<link rel="stylesheet" href="theme.css">' in head and 'localStorage.getItem("theme")' in head and "document.documentElement.dataset.theme" in head
    for hook in ('aria-pressed="false"', 'role="status"', 'localStorage.setItem("theme", next)', "prefers-color-scheme: dark"):
        assert hook in html, hook
