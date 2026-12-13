"""Render a bilingual, fictional career case with local scoring."""
from __future__ import annotations

import json
import shutil
from html import escape
from pathlib import Path

from scripts.academy_atlas import BASE, LANGUAGES, shell_header, suffix

OPTIONS = ("direct", "related", "gap")
CLAIMS = ("api", "production", "mobile", "sql")


def build_career(dest: Path, source: Path, atlas: dict) -> None:
    copy = json.loads((source / "academy" / "career-evidence.json").read_text("utf-8"))
    shutil.copyfile(source / "assets" / "academy-career.mjs", dest / "academy-career.mjs")
    expected = None
    for lang in LANGUAGES:
        items = copy[lang]["items"]
        if tuple(row["id"] for row in items) != CLAIMS or any(row["expected"] not in OPTIONS for row in items):
            raise ValueError("Invalid career exercise scenario")
        all_expected = tuple(row["expected"] for row in items)
        if expected is not None and all_expected != expected:
            raise ValueError("Conflicting expected classifications across locales")
        expected = all_expected
        d = {key: escape(value) for key, value in copy[lang].items() if key != "items"}
        options = "".join(f'<option value="{name}">{d[name]}</option>' for name in OPTIONS)
        cards, questions = [], []
        for row in items:
            name, claim, evidence, value, why = (escape(row[k]) for k in ("id", "claim", "evidence", "expected", "why"))
            cards.append(f"<li><strong>{claim}</strong> {evidence}</li>")
            questions.append(f"""<div class="ac-case">
        <label for="evidence-{name}">{claim}</label>
        <select id="evidence-{name}" data-expected="{value}" required>
          <option value="">{d['select']}</option>{options}
        </select>
        <p id="career-feedback-{name}" data-explanation hidden><strong data-claim-verdict></strong> <strong>{d[value]}.</strong> {why}</p>
      </div>""")
        tail = suffix(lang)
        other = "ru" if lang == "en" else "en"
        (dest / f"career-evidence{tail}.html").write_text(f"""<!doctype html>
<html lang="{lang}" data-fixed-lang="{lang}">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="description" content="{d['intro']}">
  <title>{d['title']} · Agent Skills Academy</title>
  <link rel="canonical" href="{BASE}career-evidence{tail}.html">
  <link rel="alternate" hreflang="{lang}" href="{BASE}career-evidence{tail}.html">
  <link rel="alternate" hreflang="{other}" href="{BASE}career-evidence{suffix(other)}.html">
  <link rel="icon" href="academy-icon.svg" type="image/svg+xml">
  <link rel="stylesheet" href="../style.css">
  <link rel="stylesheet" href="academy.css">
  <script src="../site.js" defer></script>
  <script type="module" src="academy-career.mjs"></script>
</head>
<body class="ac-body">
  <a class="skip-link" href="#career">{d['card']}</a>
  {shell_header(atlas, lang, "career-evidence")}
  <main class="ac-shell ac-capstone" id="career">
    <header class="ac-hero">
      <p class="ac-kicker">ACADEMY · CAREER</p>
      <h1>{d['title']}</h1>
      <p class="ac-lede">{d['intro']}</p>
      <p>{d['privacy']}</p>
    </header>
    <section class="ac-case"><h2>{d['card']}</h2><ol>{''.join(cards)}</ol></section>
    <noscript><p>{d['fallback']}</p></noscript>
    <form class="ac-career" data-career data-score="{d['score']}" data-claim-correct="{d['claim_correct']}" data-claim-review="{d['claim_review']}" hidden>
      <h2>{d['exercise']}</h2>
      {''.join(questions)}
      <button type="submit" class="ac-button">{d['submit']}</button>
      <p role="status"></p>
      <button type="button" class="ac-download" data-download hidden>{d['download']}</button>
    </form>
    <section class="ac-case">
      <h2>{d['reflection']}</h2><p>{d['note']}</p>
      <a href="portfolio{tail}.html">{d['port']} →</a>
    </section>
  </main>
</body>
</html>
""", encoding="utf-8")
