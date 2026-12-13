"""Run the exact bilingual AI-foundation fixtures without external services."""

from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path

import pytest

SKILLS = Path(__file__).resolve().parents[1] / ".claude/skills/ai"


@pytest.mark.parametrize(
    ("slug", "output"),
    [
        ("embeddings", "cosine: PASS"),
        ("few-shot-learning", "few-shot assembly and scoring: PASS"),
        ("function-calling", "allowlisted local dispatch: PASS"),
        ("prompt-engineering", "prompt contract: PASS"),
        ("context-engineering", "context packing: PASS"),
        ("rag-pipeline", "authorized retrieval and citation: PASS"),
    ],
)
@pytest.mark.parametrize("filename", ["SKILL.md", "SKILL.ru.md"])
def test_bilingual_foundation_fixture(
    slug: str, output: str, filename: str, tmp_path: Path
) -> None:
    text = (SKILLS / slug / filename).read_text(encoding="utf-8")
    blocks = re.findall(r"^```python\n(.*?)^```$", text, re.MULTILINE | re.DOTALL)
    if slug == "function-calling":
        assert len(blocks) == 2  # The other block is the separately tested SDK adapter.
        blocks = [block for block in blocks if "def dispatch(name: str" in block]
    assert len(blocks) == 1
    script = tmp_path / "demo.py"
    script.write_text(blocks[0], encoding="utf-8")
    run = subprocess.run(
        [sys.executable, "-I", "-S", str(script)],
        cwd=tmp_path, capture_output=True, check=False, text=True, timeout=10,
    )
    assert run.returncode == 0, run.stderr
    assert run.stdout.strip() == output
