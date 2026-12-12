"""Generate the bilingual page and plain-source downloads for the offline QA lab."""
from __future__ import annotations

import json
import shutil
from html import escape
from pathlib import Path

from scripts.academy_atlas import shell_header

BASE = "https://ssrjkk.github.io/agent-skills/academy/"


def build_qa_lab(dest: Path, source: Path, atlas: dict) -> None:
    lesson = json.loads((source / "academy" / "qa-lab.json").read_text(encoding="utf-8"))
    downloads = dest / "qa-delivery-lab"
    downloads.mkdir(exist_ok=True)
    for name in ("delivery.py", "check_delivery.py"):
        shutil.copyfile(source / "labs" / "qa-delivery" / name, downloads / name)
    for lang, alt in (("en", "ru"), ("ru", "en")):
        d = {key: escape(value) for key, value in lesson[lang].items()}
        suffix = ".ru" if lang == "ru" else ""
        alt_suffix = ".ru" if alt == "ru" else ""
        name = f"qa-lab{suffix}.html"
        page = f"""<!DOCTYPE html>
<html lang="{lang}" data-fixed-lang>
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{d['title']} · Agent Skills Academy</title>
  <meta name="description" content="{d['intro']}">
  <link rel="canonical" href="{BASE}{name}">
  <link rel="alternate" hreflang="{lang}" href="{BASE}{name}">
  <link rel="alternate" hreflang="{alt}" href="{BASE}qa-lab{alt_suffix}.html">
  <link rel="icon" href="academy-icon.svg">
  <link rel="stylesheet" href="../style.css">
  <link rel="stylesheet" href="academy.css">
  <script src="../site.js" defer></script>
</head>
<body class="ac-body">
  <a class="skip-link" href="#instructions">{d['steps']}</a>
  {shell_header(atlas, lang, "qa-lab")}
  <main class="ac-shell">
    <header class="ac-hero">
      <p class="ac-kicker">{d['label']}</p>
      <h1>{d['title']}</h1>
      <p class="ac-lede">{d['intro']}</p>
      <p class="ac-meta">{d['requirements']}</p>
    </header>
    <section class="ac-workbench" id="instructions">
      <aside class="ac-sidebar">
        <h2>{d['files']}</h2>
        <p><a href="qa-delivery-lab/delivery.py" download>{d['app']}</a></p>
        <p><a href="qa-delivery-lab/check_delivery.py" download>{d['check']}</a></p>
      </aside>
      <div class="ac-case">
        <h2>{d['steps']}</h2>
        <p>{d['rule']}</p>
        <ol>
          <li><p>{d['reproduce']}</p><pre><code>python check_delivery.py --report before.json</code></pre></li>
          <li><p>{d['repair']}</p><pre><code>python check_delivery.py --report after.json</code></pre></li>
        </ol>
        <p>{d['windows']}</p>
        <p>{d['verify']}</p>
        <details><summary>{d['hint_title']}</summary><p>{d['hint']}</p></details>
        <p>{d['scope']}</p>
        <p><a href="qa-capstone{suffix}.html">{'Дальше: самостоятельный QA-проект' if lang == 'ru' else 'Next: independent QA capstone'} →</a></p>
        <p><a href="qa-api{suffix}.html">← {d['back']}</a></p>
      </div>
    </section>
  </main>
</body>
</html>
"""
        (dest / name).write_text(page, encoding="utf-8")
