"""Render the Academy shell and routes without client-side fetches."""
from __future__ import annotations

import json
from html import escape
from pathlib import Path

BASE = "https://ssrjkk.github.io/agent-skills/academy/"
LANGUAGES = ("en", "ru")
TRACKS = {
    "qa": ("practice", "qa-path{suffix}.html"),
    "ai": ("practice", "ml-eval{suffix}.html"),
    "web3": ("practice", "web3-receipts{suffix}.html"),
    "devops": ("roadmap", "../roadmaps/devops.html"),
}


def suffix(lang: str) -> str:
    return ".ru" if lang == "ru" else ""


def read_atlas(root: Path) -> dict:
    data = json.loads((root / "academy" / "atlas.json").read_text(encoding="utf-8"))
    rows = data["tracks"]
    if data["schema"] != 1 or [r["id"] for r in rows] != list(TRACKS):
        raise ValueError("invalid Academy atlas schema")
    for index, row in enumerate(rows, 1):
        if (row["status"], row["href"]) != TRACKS[row["id"]] or row["coordinate"] != f"{index:02d}":
            raise ValueError("unsupported Academy track link or status")
    required = {
        "library", "map", "practice_nav", "nav_label", "switch", "edition", "title_line", "title_accent",
        "intro", "start", "browse", "map_title", "map_copy", "progress", "local", "continue", "revisit",
        "checked", "practice", "roadmap", "open", "routes", "milestones", "all_checked",
        "saved_badge", "locked_badge", "qa_badge", "ai_badge", "web3_badge",
        "backup_title", "backup_info", "backup_export", "backup_file", "backup_import", "backup_selected",
        "backup_saved", "backup_restored", "backup_invalid", "backup_failed",
    }
    for lang in LANGUAGES:
        d = data[lang]
        if d.keys() != required or d["routes"].keys() != TRACKS.keys():
            raise ValueError(f"incomplete Academy atlas translation: {lang}")
        if any(not isinstance(d[k], str) or not d[k].strip() for k in required - {"routes"}):
            raise ValueError(f"invalid Academy atlas translations: {lang}")
        if any(not isinstance(values, list) or len(values) != 2 or not all(
                isinstance(v, str) and v.strip() for v in values) for values in d["routes"].values()):
            raise ValueError(f"invalid Academy atlas route copy: {lang}")
    return data


def shell_header(atlas: dict, lang: str, slug: str) -> str:
    d = atlas[lang]
    tail = suffix(lang)
    alt = "en" if lang == "ru" else "ru"
    other = suffix(alt)
    current = ' aria-current="page"' if slug == "index" else ""
    in_qa = ' aria-current="location"' if slug in {"qa", "qa-api", "qa-design", "qa-path", "qa-lab", "qa-capstone", "qualix-contract-lab"} else ""
    in_library = ' aria-current="page"' if slug == "library" else ""
    return f"""<header class="ac-mast">
    <a class="ac-brand" href="index{tail}.html"{current}>
      <svg aria-hidden="true" viewBox="0 0 32 32" width="30" height="30" fill="none">
        <path d="M6 10l10 4 10-4M6 16l10 4 10-4M6 22l10 4 10-4" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"/>
      </svg><span>Agent Skills <strong>Academy</strong></span>
    </a>
    <nav aria-label="{escape(d['nav_label'])}">
      <a href="library{tail}.html"{in_library}>{escape(d['library'])}</a>
      <a href="index{tail}.html#atlas">{escape(d['map'])}</a>
      <a href="qa-path{tail}.html"{in_qa}>{escape(d['practice_nav'])}</a>
      <a href="{slug}{other}.html" hreflang="{alt}" lang="{alt}" aria-label="{alt.upper()} · {escape(d['switch'])}">{alt.upper()}</a>
    </nav>
  </header>"""


def atlas_html(atlas: dict, lang: str, case_id: str, version: int, api_id: str, api_version: int, third_key: str) -> str:
    d = atlas[lang]
    tail = suffix(lang)
    alt = "en" if lang == "ru" else "ru"
    other = suffix(alt)
    def tr(key: str) -> str:
        return escape(d[key])
    nodes = []
    panels = []
    for row in atlas["tracks"]:
        route = row["id"]
        name, blurb = map(escape, d["routes"][route])
        coordinate = row["coordinate"]
        status = tr(row["status"])
        href = row["href"].format(suffix=tail)
        nodes.append(f'<a class="atlas-node atlas-{route}" href="#atlas-{route}" data-atlas-node="{route}">'
                     f'<span class="atlas-coordinate">{coordinate}</span><strong>{name}</strong><small>{status}</small></a>')
        panels.append(f'<article class="atlas-panel" id="atlas-{route}" data-atlas-panel="{route}" tabindex="-1">'
                      f'<p class="ac-kicker">{coordinate} / {status}</p><h3>{name}</h3><p>{blurb}</p>'
                      f'<a href="{href}">{tr("open")} →</a></article>')
    return f"""<!doctype html>
<html lang="{lang}" data-fixed-lang="{lang}">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="description" content="{tr('intro')}">
  <meta name="theme-color" content="#080b10">
  <link rel="icon" href="academy-icon.svg" type="image/svg+xml">
  <title>Agent Skills Academy · {tr('map')}</title>
  <link rel="canonical" href="{BASE}index{tail}.html">
  <link rel="alternate" hreflang="{lang}" href="{BASE}index{tail}.html">
  <link rel="alternate" hreflang="{alt}" href="{BASE}index{other}.html">
  <link rel="stylesheet" href="../style.css">
  <link rel="stylesheet" href="academy.css">
  <script src="../site.js" defer></script>
  <script src="academy-home.js" defer></script>
</head>
<body class="ac-body atlas-body">
  <a class="skip-link" href="#atlas">{tr('browse')}</a>
  {shell_header(atlas, lang, "index")}
  <main class="ac-shell">
    <section class="atlas-hero" aria-labelledby="atlas-title">
      <div class="atlas-intro">
        <p class="ac-kicker">{tr('edition')}</p>
        <h1 id="atlas-title">{tr('title_line')}<br><span>{tr('title_accent')}</span></h1>
        <p class="atlas-lede">{tr('intro')}</p>
        <div class="atlas-actions">
          <a class="ac-button" href="qa-path{tail}.html" data-atlas-start data-first="qa{tail}.html" data-next="qa-api{tail}.html" data-third="qa-design{tail}.html"
             data-path="qa-path{tail}.html" data-start="{tr('start')}" data-continue="{tr('continue')}" data-revisit="{tr('revisit')}">{tr('start')} →</a>
          <a href="#atlas">{tr('browse')} ↓</a>
        </div>
      </div>
      <section class="atlas-progress" aria-labelledby="atlas-progress-title"
               data-case-one="{escape(case_id)}-v{version}" data-case-two="{escape(api_id)}-v{api_version}" data-case-three="{escape(third_key)}">
        <h2 id="atlas-progress-title" class="ac-kicker">{tr('progress')}</h2>
        <p><strong data-progress-count>0 / 3</strong> <span>{tr('checked')}</span></p>
        <progress value="0" max="3" aria-labelledby="atlas-progress-title"></progress>
        <small>{tr('local')}</small>
      </section>
    </section>
    <section class="atlas-milestones" data-milestones hidden aria-labelledby="milestones-title"
             data-earned="{tr('saved_badge')}" data-unearned="{tr('locked_badge')}">
      <h2 id="milestones-title">{tr('milestones')}</h2>
      <p><strong data-total-count>0 / 5</strong> {tr('all_checked')}. {tr('local')}</p>
      <ul>
        <li data-milestone data-keys="{escape(case_id)}-v{version} {escape(api_id)}-v{api_version} {escape(third_key)}">
          <a href="qa-path{tail}.html">{tr('qa_badge')}</a><small data-badge-status>{tr('locked_badge')}</small></li>
        <li data-milestone data-keys="ml-mae-01-v1">
          <a href="ml-eval{tail}.html">{tr('ai_badge')}</a><small data-badge-status>{tr('locked_badge')}</small></li>
        <li data-milestone data-keys="web3-receipts-01-v1">
          <a href="web3-receipts{tail}.html">{tr('web3_badge')}</a><small data-badge-status>{tr('locked_badge')}</small></li>
      </ul>
    </section>
    <details class="atlas-backup" data-progress-backup hidden
             data-selected="{tr('backup_selected')}" data-saved="{tr('backup_saved')}"
             data-restored="{tr('backup_restored')}" data-invalid="{tr('backup_invalid')}" data-failed="{tr('backup_failed')}">
      <summary>{tr('backup_title')}</summary>
      <p>{tr('backup_info')}</p>
      <button class="ac-button" type="button" data-backup-export>{tr('backup_export')}</button>
      <div class="atlas-backup-input">
        <label for="atlas-backup-file">{tr('backup_file')}</label>
        <input id="atlas-backup-file" type="file" accept=".json,application/json">
        <button class="ac-button" type="button" data-backup-import>{tr('backup_import')}</button>
      </div>
      <p data-backup-status role="status" aria-live="polite"></p>
    </details>
    <p><a href="portfolio{tail}.html">{'Собрать портфолио из отчётов' if lang == 'ru' else 'Build a portfolio from lab reports'} →</a></p>
    <p><a href="career-evidence{tail}.html">{'Потренировать аргументы для вакансии' if lang == 'ru' else 'Practice evidence for a job application'} →</a></p>
    <section class="atlas-layout" id="atlas" aria-labelledby="atlas-map-title">
      <header><h2 id="atlas-map-title">{tr('map_title')}</h2><p>{tr('map_copy')}</p></header>
      <div class="atlas-map">
        <svg class="atlas-wires" viewBox="0 0 800 380" preserveAspectRatio="none" aria-hidden="true">
          <path d="M400 190H316L180 85M400 190H484L620 85M400 190H316L180 295M400 190H484L620 295"/>
          <circle cx="400" cy="190" r="58"/><circle cx="400" cy="190" r="78"/>
        </svg>
        <span class="atlas-hub" aria-hidden="true">AS<span>+</span></span>
        {''.join(nodes)}
      </div>
      <div class="atlas-panels">{''.join(panels)}</div>
    </section>
  </main>
</body>
</html>
"""
