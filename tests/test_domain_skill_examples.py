"""Execute the bilingual synthetic finance/healthcare recipes with no network or data."""

import re
import subprocess
import sys
from pathlib import Path

import pytest

SKILLS = Path(__file__).resolve().parents[1] / ".claude/skills"


@pytest.mark.parametrize(
    ("topic", "skill", "module", "checks"),
    [
        ("finance", "algorithmic-trading", "backtest.py", "check_backtest.py"),
        ("finance", "risk-modeling", "tail_risk.py", "check_tail.py"),
        ("healthcare", "hipaa-compliance", "audit_policy.py", "check_policy.py"),
        ("healthcare", "hl7-fhir", "fhir_pages.py", "check_pages.py"),
    ],
)
@pytest.mark.parametrize("lang", ["en", "ru"])
def test_domain_examples(
    topic: str, skill: str, module: str, checks: str, lang: str, tmp_path: Path,
) -> None:
    filename = "SKILL.md" if lang == "en" else "SKILL.ru.md"
    text = (SKILLS / topic / skill / filename).read_text(encoding="utf-8")
    sources = [m.group(1) for m in re.finditer(r"^```python\n(.*?)^```$", text, re.M | re.S)]
    assert len(sources) == 2
    assert [source.splitlines()[0] for source in sources] == [f"# {module}", f"# {checks}"]
    for name, source in zip((module, checks), sources, strict=True):
        (tmp_path / name).write_text(source, encoding="utf-8")
    result = subprocess.run(
        [sys.executable, "-I", "-c", "import runpy, sys; sys.path.insert(0, '.'); "
         "runpy.run_path(sys.argv[1], run_name='__main__')", checks],
        cwd=tmp_path, capture_output=True, text=True, timeout=15, check=False,
    )
    assert result.returncode == 0, result.stdout + result.stderr
