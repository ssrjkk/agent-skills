"""Build the QA capstone page and its reproducible learner download."""
from __future__ import annotations

import json
from html import escape
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

from scripts.academy_atlas import BASE, LANGUAGES, shell_header, suffix

LEARNER_FILES = ("README.md", "README.ru.md", "order_lifecycle.py", "contract_checks.py", "run_lab.py")
ARCHIVE = "qa-capstone-v1.zip"


def build_qa_capstone(dest: Path, source: Path, atlas: dict) -> None:
    lesson = json.loads((source / "academy" / "qa-capstone.json").read_text(encoding="utf-8"))
    lab = source / "labs" / "qa-capstone"
    with ZipFile(dest / ARCHIVE, "w") as archive:
        for name in LEARNER_FILES:
            item = ZipInfo(f"qa-capstone/{name}")
            item.compress_type = ZIP_DEFLATED
            item.external_attr = 0o100644 << 16
            archive.writestr(item, (lab / name).read_bytes())
    for lang in LANGUAGES:
        d = {key: escape(value) for key, value in lesson[lang].items()}
        tail = suffix(lang)
        alt = "ru" if lang == "en" else "en"
        file = f"qa-capstone{tail}.html"
        page = f"""<!doctype html>
<html lang="{lang}" data-fixed-lang="{lang}">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="description" content="{d['intro']}">
  <title>{d['title']} · Agent Skills Academy</title>
  <link rel="canonical" href="{BASE}{file}">
  <link rel="alternate" hreflang="{lang}" href="{BASE}{file}">
  <link rel="alternate" hreflang="{alt}" href="{BASE}qa-capstone{suffix(alt)}.html">
  <link rel="icon" href="academy-icon.svg" type="image/svg+xml">
  <link rel="stylesheet" href="../style.css">
  <link rel="stylesheet" href="academy.css">
  <script src="../site.js" defer></script>
</head>
<body class="ac-body">
  <a class="skip-link" href="#assignment">{d['steps']}</a>
  {shell_header(atlas, lang, "qa-capstone")}
  <main class="ac-shell ac-capstone">
    <header class="ac-hero">
      <p class="ac-kicker">{d['label']}</p>
      <h1>{d['title']}</h1>
      <p class="ac-lede">{d['intro']}</p>
      <p>{d['requirements']}</p>
      <a class="ac-button" href="{ARCHIVE}" download>{d['download']}</a>
    </header>
    <section class="ac-case" id="assignment">
      <h2>{d['steps']}</h2>
      <ol>
        <li>{d['step1']}</li>
        <li>{d['step2']}</li>
        <li>{d['step3']}</li>
      </ol>
      <pre><code>python run_lab.py --fixture regression --evidence evidence-regression.json
python run_lab.py --fixture correct --evidence evidence-correct.json</code></pre>
      <p>{d['evidence']}</p>
      <p><a href="qa-path{tail}.html">← {d['back']}</a></p>
    </section>
  </main>
</body>
</html>
"""
        (dest / file).write_text(page, encoding="utf-8")
