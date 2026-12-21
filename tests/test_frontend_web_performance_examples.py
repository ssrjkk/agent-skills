"""Execute the web-performance static weight audit on the specimen and on broken markup."""

from __future__ import annotations

import re
import runpy
import subprocess
import sys
from pathlib import Path

SKILL = Path(__file__).resolve().parents[1] / ".claude/skills/frontend/web-performance"
FENCE = re.compile(r"(?m)^\x60\x60\x60(\w+)\n([\s\S]*?)^\x60\x60\x60$")


def _fences(edition: str) -> list[tuple[str, str]]:
    return FENCE.findall((SKILL / edition).read_text(encoding="utf-8"))


def _blocks() -> dict[str, str]:
    english = _fences("SKILL.md")
    result: dict[str, str] = {}
    for language, source in english:
        result.setdefault(language, source)
    texts = [source for language, source in english if language == "text"]
    result["budgets"], result["checklist"] = texts[0], texts[1]
    return result


def _audit(script_text: str, tmp_path: Path, html: str) -> tuple[list[str], set[str]]:
    script = tmp_path / "page_audit.py"
    if not script.exists():
        script.write_text(script_text, encoding="utf-8")
    module = runpy.run_path(str(script))
    page = module["WeightAudit"]()
    page.feed(html)
    page.close()
    return page.problems, page.origins


def test_both_editions_share_identical_code_blocks() -> None:
    english = _fences("SKILL.md")
    assert english == _fences("SKILL.ru.md")
    assert [language for language, _ in english] == ["text", "python", "html", "js", "text"]


def test_audit_passes_the_specimen_and_reports_the_summary(tmp_path: Path) -> None:
    blocks = _blocks()
    script = tmp_path / "page_audit.py"
    script.write_text(blocks["python"], encoding="utf-8")
    page = tmp_path / "index.html"
    page.write_text(blocks["html"], encoding="utf-8")
    run = subprocess.run([sys.executable, str(script), str(page)], capture_output=True, text=True, timeout=30, check=False)
    assert run.returncode == 0 and run.stderr == ""
    assert run.stdout.splitlines() == ["Static weight audit OK", "images: 2, lazy or LCP-prioritized: 2, third-party origins: 0"]
    page.write_text(blocks["html"].replace('<script src="app.js" defer></script>', '<script src="app.js"></script>'), encoding="utf-8")
    broken = subprocess.run([sys.executable, str(script), str(page)], capture_output=True, text=True, timeout=30, check=False)
    assert broken.returncode == 1 and "blocking-script" in broken.stdout


def test_audit_catches_weight_regressions_and_respects_allowed_patterns(tmp_path: Path) -> None:
    python = _blocks()["python"]
    bad = (
        "<html><head><title>Heavy</title>"
        "<script src='https://cdn.example.com/analytics.js'></script>"
        "<script src='/app.js' defer></script><script src='/worker.js' async></script><script type='module' src='/m.js'></script>"
        "<link rel='preload' as='font' href='/f.woff2'><link rel='preload' as='image' href='/hero.jpg'>"
        "</head><body>"
        "<img src='hero.jpg'>"
        "<img src='below.jpg' width='400' height='300'>"
        "<img src='top.jpg' width='800' height='400' loading='lazy' fetchpriority='high'>"
        "<iframe src='https://video.example.com/embed/1'></iframe>"
        "<iframe src='/ok.html' loading='lazy'></iframe>"
        "</body></html>"
    )
    problems, origins = _audit(python, tmp_path, bad)
    joined = "\n".join(problems)
    for code in ("blocking-script", "font-preload-cors", "preload-image", "img-dimensions", "img-lazy", "img-lcp", "iframe-lazy"):
        assert code in joined, (code, joined)
    assert origins == {"cdn.example.com", "video.example.com"}
    assert joined.count("blocking-script") == 1  # defer, async and module scripts are allowed
    assert joined.count("iframe-lazy") == 1
    good = "<html><head><title>Light</title></head><body><img src='a.jpg' width='4' height='3' loading='lazy'><img src='b.jpg' width='4' height='3' fetchpriority='high'></body></html>"
    assert _audit(python, tmp_path, good)[0] == []


def test_specimen_keeps_the_performance_hooks() -> None:
    blocks = _blocks()
    html = blocks["html"]
    for hook in (
        '<link rel="preload" as="image"', 'fetchpriority="high"', '<script src="app.js" defer></script>', 'width="640" height="360"',
        'width="640" height="320" loading="lazy"', "decoding=\"async\"", '<iframe loading="lazy" title="Embedded field note"', 'role="status"',
    ):
        assert hook in html, hook
    assert 'document.querySelector("#status")' in blocks["js"]
    assert "defer" in blocks["html"] and "Deferred script" in blocks["js"]
    for needle in ("LCP", "INP", "CLS", "<= 2.5 s", "<= 200 ms", "<= 0.1", "75th percentile"):
        assert needle in blocks["budgets"], needle
    for step in ("Field data", "LCP", "INP", "CLS", "Fonts", "Third parties"):
        assert step in blocks["checklist"], step
