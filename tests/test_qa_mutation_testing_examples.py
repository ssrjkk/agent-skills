"""Run the mutation-testing harness on the sample cart module and its tests."""

from __future__ import annotations

import re
import runpy
import shutil
import subprocess
import sys
from pathlib import Path

SKILL = Path(__file__).resolve().parents[1] / ".claude/skills/qa/mutation-testing"
FENCE = re.compile(r"(?m)^\x60\x60\x60(\w+)\n([\s\S]*?)^\x60\x60\x60$")


def _fences(edition: str) -> list[tuple[str, str]]:
    return FENCE.findall((SKILL / edition).read_text(encoding="utf-8"))


def _blocks() -> dict[str, str]:
    english = _fences("SKILL.md")
    pythons = [source for language, source in english if language == "python"]
    return {
        "cart": pythons[0],
        "tests": pythons[1],
        "harness": pythons[2],
        "output": next(source for language, source in english if language == "text"),
    }


def _workspace(tmp_path: Path) -> Path:
    blocks = _blocks()
    work = tmp_path / "cart"
    work.mkdir()
    (work / "cart.py").write_text(blocks["cart"], encoding="utf-8")
    (work / "test_cart.py").write_text(blocks["tests"], encoding="utf-8")
    (work / "mutate.py").write_text(blocks["harness"], encoding="utf-8")
    return work


def _run(work: Path, script: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run([sys.executable, script], cwd=work, capture_output=True, text=True, timeout=90, check=False)


def test_both_editions_share_identical_code_blocks() -> None:
    english = _fences("SKILL.md")
    assert english == _fences("SKILL.ru.md")
    assert [language for language, _ in english] == ["python", "python", "python", "text"]


def test_harness_finds_the_surviving_boundary_and_reaches_full_score_after_the_fix(tmp_path: Path) -> None:
    work = _workspace(tmp_path)
    cart_before = (work / "cart.py").read_bytes()
    baseline = _run(work, "test_cart.py")
    assert baseline.returncode == 0, baseline.stdout + baseline.stderr

    first = _run(work, "mutate.py")
    assert first.returncode == 1 and first.stderr == ""
    assert first.stdout.splitlines() == [
        "survived line 11: return subtotal >= 5000 or member -> return subtotal > 5000 or member",
        "mutation score: 3/4 = 75% (threshold 80%)",
    ]

    tests_path = work / "test_cart.py"
    tests = tests_path.read_text(encoding="utf-8")
    tests = tests.replace(
        "        self.assertTrue(is_free_shipping(6000, False))",
        "        self.assertTrue(is_free_shipping(5000, False))\n"
        "        self.assertFalse(is_free_shipping(4999, False))\n"
        "        self.assertTrue(is_free_shipping(6000, False))",
    )
    tests_path.write_text(tests, encoding="utf-8")
    second = _run(work, "mutate.py")
    assert second.returncode == 0 and second.stdout.strip() == "mutation score: 4/4 = 100% (threshold 80%)"
    assert _run(work, "test_cart.py").returncode == 0
    assert (work / "cart.py").read_bytes() == cart_before, "the harness must not modify the working files"


def test_harness_mutates_tokens_not_text_and_reports_triage_rules(tmp_path: Path) -> None:
    work = _workspace(tmp_path)
    mutants = runpy.run_path(str(work / "mutate.py"))["mutants"]
    assert mutants('raise ValueError("discount must be between 0 and 100")') == []
    assert mutants("x = a >= b or c  # a <= b") == [(1, "x = a > b or c  # a <= b"), (1, "x = a >= b and c  # a <= b")]
    assert len(mutants(_blocks()["cart"])) == 4
    output = _blocks()["output"]
    for verdict in ("missing assertion", "equivalent mutant", "dead code", "100%"):
        assert verdict in output, verdict
    shutil.rmtree(work)
