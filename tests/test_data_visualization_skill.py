"""Replay both published chart samples, without a display or network loader."""
from __future__ import annotations

import json
import os
import re
import subprocess
from html.parser import HTMLParser
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / ".claude/skills/data/data-visualization"


class HtmlScripts(HTMLParser):
    def __init__(self, source: str) -> None:
        super().__init__()
        self.script_src: list[str] = []
        self.document_language = ""
        self.feed(source)

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        values = dict(attrs)
        if tag == "script" and (src := values.get("src")):
            self.script_src.append(src)
        if tag == "html":
            self.document_language = values.get("lang") or ""


@pytest.mark.parametrize("lang,names", [
    ("en", ("North", "Central", "South")),
    ("ru", ("Север", "Центр", "Юг")),
])
def test_both_documented_examples_run_headless(tmp_path: Path, lang: str, names: tuple[str, ...]) -> None:
    python_executable = os.environ.get("DATA_VIZ_PYTHON")
    if not python_executable:
        pytest.skip("Set DATA_VIZ_PYTHON to an environment with matplotlib and plotly.")
    file = SKILL / ("SKILL.md" if lang == "en" else "SKILL.ru.md")
    scripts = re.findall(r"(?ms)^```python\n(.*?)^```$", file.read_text(encoding="utf-8"))
    assert len(scripts) == 2
    config_dir = tmp_path / "mplconfig"
    config_dir.mkdir()
    env = {**os.environ, "MPLCONFIGDIR": str(config_dir), "XDG_CACHE_HOME": str(config_dir), "DISPLAY": ""}
    for name, code in zip(("static_chart.py", "interactive_chart.py"), scripts, strict=True):
        script = tmp_path / name
        script.write_text(code, encoding="utf-8")
        subprocess.run([python_executable, str(script)], check=True, cwd=tmp_path, env=env, timeout=30)
    data = (tmp_path / "orders-by-region.png").read_bytes()
    assert data.startswith(b"\x89PNG\r\n\x1a\n")
    assert len(data) > 1000
    markup = (tmp_path / "orders-by-region.html").read_text(encoding="utf-8")
    parser = HtmlScripts(markup)
    assert parser.document_language == lang
    assert not parser.script_src
    decoder = json.JSONDecoder()
    remaining = markup.rsplit("Plotly.newPlot(", 1)[-1].lstrip()
    for _ in range(2):  # element ID, traces
        _, end = decoder.raw_decode(remaining)
        remaining = remaining[end:].lstrip().removeprefix(",").lstrip()
    layout, _ = decoder.raw_decode(remaining)
    assert layout["yaxis"]["range"] == [0, 30]
    assert "<p>" + "; ".join(f"{n}: {c}" for n, c in zip(names, (10, 25, 15), strict=True)) + "</p>" in markup
