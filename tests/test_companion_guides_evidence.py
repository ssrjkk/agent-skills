"""Exercise Map 22's exact offline check and the companion publication paths."""

import importlib
import re
import subprocess
import sys
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[1]
GUIDES = ROOT / "roadmaps" / "guides"
PREFIX = "https://ssrjkk.github.io/agent-skills/"
FILES = (
    "00_README",
    "21_VibeCoding_GitHub_Ecosystem_and_MCP_Map",
    "22_VibeCoding_SEO_SSR_and_Performance_Map",
    "23_AI_Coder_Portal_Learning_Practice_Career_Blueprint",
)


def test_companions_have_canonical_pages_clickable_navigation_and_existing_site_links(tmp_path: Path) -> None:
    # The build script is separately tested; keep its internal annotations outside the SDK mypy target.
    importlib.import_module("scripts.build_docs").build_guides(tmp_path, source_dir=ROOT)
    overview = (tmp_path / "guides.html").read_text(encoding="utf-8")
    for slug in FILES:
        page = (tmp_path / "guides" / f"{slug}.html").read_text(encoding="utf-8")
        source = (GUIDES / f"{slug}.md").read_text(encoding="utf-8")
        assert f'href="guides/{slug}.html" hreflang="ru"' in overview
        assert f'rel="canonical" href="{PREFIX}guides/{slug}.html"' in page
        assert '<html lang="ru"' in page
        assert 'href="../guides.html"' in page
        for link in re.findall(r"\]\((" + re.escape(PREFIX) + r"[^)]+)\)", source):
            assert f'href="{link}"' in page
            local_path = urlsplit(link).path.removeprefix("/agent-skills/")
            assert (ROOT / "docs" / local_path).is_file(), local_path


def test_map_22_rejects_duplicate_canonical_and_bad_open_graph(tmp_path: Path) -> None:
    text = (GUIDES / f"{FILES[2]}.md").read_text(encoding="utf-8")
    python, = re.findall(r"(?ms)^```python\n(.*?)^```$", text)
    html, = re.findall(r"(?ms)^```html\n(.*?)^```$", text)
    app = tmp_path / "audit_html.py"
    page = tmp_path / "page.html"
    app.write_text(python, encoding="utf-8")
    argv = [sys.executable, str(app), str(page), "https://example.com/catalog/"]

    page.write_text(html, encoding="utf-8")
    ok = subprocess.run(argv, text=True, capture_output=True, check=False, timeout=10)
    assert ok.returncode == 0 and ok.stdout.strip() == "OK"

    page.write_text(
        html.replace('content="https://example.com/photo.jpg"', 'content="/photo.jpg"').replace(
            "</head>", '<link rel="canonical" href="https://example.com/catalog/">\n</head>',
        ),
        encoding="utf-8",
    )
    failed = subprocess.run(argv, text=True, capture_output=True, check=False, timeout=10)
    assert failed.returncode == 1
    assert failed.stdout.splitlines() == ["expected one matching canonical", "expected absolute HTTPS og:image"]
