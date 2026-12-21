"""Run the load report script on the slow and clean latency samples."""

from __future__ import annotations

import re
import runpy
import subprocess
import sys
from pathlib import Path

SKILL = Path(__file__).resolve().parents[1] / ".claude/skills/qa/load-testing"
FENCE = re.compile(r"(?m)^\x60\x60\x60(\w+)\n([\s\S]*?)^\x60\x60\x60$")


def _fences(edition: str) -> list[tuple[str, str]]:
    return FENCE.findall((SKILL / edition).read_text(encoding="utf-8"))


def _blocks() -> dict[str, object]:
    english = _fences("SKILL.md")
    texts = [source for language, source in english if language == "text"]
    output = texts[1]
    clean = output.split("Clean sample samples-ok.txt:\n", 1)[1].split("\n\n$ python load_report.py samples-ok.txt 10", 1)[0]
    return {
        "slow": texts[0],
        "python": next(source for language, source in english if language == "python"),
        "output": output,
        "model": texts[2],
        "clean": clean,
    }


def test_both_editions_share_identical_code_blocks() -> None:
    english = _fences("SKILL.md")
    assert english == _fences("SKILL.ru.md")
    assert [language for language, _ in english] == ["text", "python", "text", "text"]


def test_report_fails_the_slow_samples_and_passes_the_clean_ones(tmp_path: Path) -> None:
    blocks = _blocks()
    script = tmp_path / "load_report.py"
    script.write_text(str(blocks["python"]), encoding="utf-8")
    (tmp_path / "samples-slow.txt").write_text(str(blocks["slow"]), encoding="utf-8")
    (tmp_path / "samples-ok.txt").write_text(str(blocks["clean"]), encoding="utf-8")

    def run(name: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run([sys.executable, "load_report.py", name, "10"], cwd=tmp_path, capture_output=True, text=True, timeout=30, check=False)

    slow = run("samples-slow.txt")
    assert slow.returncode == 1 and slow.stderr == ""
    assert slow.stdout.strip().splitlines() == [
        "requests=20 rps=2.0 error_rate_pct=5.0 mean_ms=346.2 p50_ms=95.0 p95_ms=1500.0 p99_ms=2200.0",
        "breach: p95_ms 1500.0 > 600",
        "breach: p99_ms 2200.0 > 1000",
        "breach: error_rate_pct 5.0 > 1.0",
    ]
    ok = run("samples-ok.txt")
    assert ok.returncode == 0
    assert ok.stdout.strip().splitlines() == [
        "requests=20 rps=2.0 error_rate_pct=0.0 mean_ms=168.8 p50_ms=95.0 p95_ms=500.0 p99_ms=550.0",
        "SLO OK",
    ]
    output = str(blocks["output"])
    for line in slow.stdout.strip().splitlines() + ok.stdout.strip().splitlines():
        assert line in output, line


def test_percentile_report_and_breach_functions(tmp_path: Path) -> None:
    script = tmp_path / "load_report.py"
    script.write_text(str(_blocks()["python"]), encoding="utf-8")
    module = runpy.run_path(str(script))
    percentile, report, breaches = module["percentile"], module["report"], module["breaches"]
    assert percentile([10, 20, 30, 40], 50) == 20
    assert percentile([10, 20, 30, 40], 95) == 40
    assert percentile([30, 10, 20], 50) == 20 and percentile([5], 99) == 5
    metrics = report([(100.0, 200), (100.0, 404), (100.0, 200)], 2.0)
    assert metrics == {
        "requests": 3, "rps": 1.5, "error_rate_pct": 0.0, "mean_ms": 100.0, "p50_ms": 100.0, "p95_ms": 100.0, "p99_ms": 100.0,
    }
    assert breaches(metrics) == []
    slow = report([(100.0, 200), (200.0, 500)], 2.0)
    assert slow["rps"] == 1.0 and slow["error_rate_pct"] == 50.0 and slow["mean_ms"] == 150.0
    assert breaches(slow) == ["error_rate_pct 50.0 > 1.0"]
    assert breaches(report([(700.0, 200), (1200.0, 200)], 1.0)) == ["p95_ms 1200.0 > 600", "p99_ms 1200.0 > 1000"]


def test_workload_model_table_names_open_and_closed_modes() -> None:
    model = str(_blocks()["model"])
    for needle in ("open model", "closed model", "constant-arrival-rate", "coordinated omission", "p95 <= 600 ms", "p99 <= 1000 ms"):
        assert needle in model, needle
