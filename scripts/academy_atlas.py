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


def progress_not_saved(lang: str) -> str:
    return (
        "Прогресс не сохранился. Проверь настройки хранения данных сайта и отправь ответ ещё раз."
        if lang == "ru" else
        "Progress was not saved. Check the site's storage settings and submit your answer again."
    )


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
    theme_label = "Включить светлую тему" if lang == "ru" else "Switch to light theme"
    prepaint = """<script>(function(){var t;try{t=localStorage.getItem('theme')}catch(e){}if(!t){try{t=sessionStorage.getItem('theme')}catch(e){}}if(t==='light'||t==='dark')document.documentElement.dataset.siteTheme=t})();</script>"""
    return f"""{prepaint}<header class="ac-mast">
    <a class="ac-brand" href="index{tail}.html"{current}>
      <svg aria-hidden="true" viewBox="0 0 32 32" width="30" height="30" fill="none">
        <path d="M6 10l10 4 10-4M6 16l10 4 10-4M6 22l10 4 10-4" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"/>
      </svg><span>Agent Skills <strong>Academy</strong></span>
    </a>
    <nav aria-label="{escape(d['nav_label'])}">
      <a href="library{tail}.html"{in_library}>{escape(d['library'])}</a>
      <a href="index{tail}.html#atlas">{escape(d['map'])}</a>
      <a href="qa-path{tail}.html"{in_qa}>{escape(d['practice_nav'])}</a>
      <button type="button" class="theme-toggle ac-theme-toggle" onclick="toggleTheme()" aria-label="{theme_label}">☾</button>
      <a href="{slug}{other}.html" hreflang="{alt}" lang="{alt}" aria-label="{alt.upper()} · {escape(d['switch'])}">{alt.upper()}</a>
    </nav>
  </header>"""


def journey_steps(lang: str, case_id: str, version: int, api_id: str, api_version: int, third_key: str) -> tuple:
    tail = suffix(lang)
    qa_keys = (f"{case_id}-v{version}", f"{api_id}-v{api_version}", third_key)
    return (
        (qa_keys[0], f"qa{tail}.html", "QA · Shipping rule", "QA · Правило доставки"),
        (qa_keys[1], f"qa-api{tail}.html", "QA · API contract", "QA · Контракт API"),
        (qa_keys[2], f"qa-design{tail}.html", "QA · Test design", "QA · Тест-дизайн"),
        ("ml-mae-01-v1", f"ml-eval{tail}.html", "ML · Compare errors", "ML · Сравнение ошибок"),
        ("web3-receipts-01-v1", f"web3-receipts{tail}.html", "Web3 · Read a receipt", "Web3 · Чтение квитанции"),
    )


def practice_journey(lang: str, training: tuple, current: str) -> str:
    ru = lang == "ru"
    tail = suffix(lang)
    title, opened, checked, unavailable, complete, go, back, again = (
        ("Маршрут практики", "Шаг", "Проверено", "Браузер не сохраняет прогресс",
         "Все пять практик проверены", "Дальше", "Весь маршрут", "Собрать портфолио") if ru else
        ("Practice route", "Step", "Checked", "This browser cannot save progress",
         "All five exercises checked", "Next", "View full route", "Build your portfolio")
    )
    step_current = ' aria-current="step"'
    steps = "".join(
        f'<li data-practice-key="{escape(key)}" title="{escape(en if not ru else localized)}">'
        f'<a href="{escape(href)}"'
        f'{step_current if key == current else ""}'
        f' aria-label="{index:02} · {escape(en if not ru else localized)}" data-practice-label="{escape(en if not ru else localized)}">{index:02}<span aria-hidden="true">✓</span></a></li>'
        for index, (key, href, en, localized) in enumerate(training, 1)
    )
    position = next(index for index, (key, *_fields) in enumerate(training, 1) if key == current)
    return f"""
    <section class="practice-journey" aria-labelledby="practice-journey-title"
        data-practice-journey data-checked="{checked}" data-unavailable="{unavailable}"
        data-complete="{complete}" data-go="{go}" data-portfolio="portfolio{tail}.html" data-again="{again}">
      <div>
        <h2 id="practice-journey-title">{title}</h2>
        <p>{opened} {position} / {len(training)}</p>
      </div>
      <ol aria-label="{title}">{steps}</ol>
      <p class="practice-summary" role="status" data-practice-summary></p>
      <div class="practice-actions">
        <a class="ac-button" data-practice-action hidden href="index{tail}.html#journey"></a>
        <a href="index{tail}.html#journey">{back} ↑</a>
      </div>
    </section>
    <script src="academy-journey.js" defer></script>
"""
def atlas_html(atlas: dict, lang: str, case_id: str, version: int, api_id: str, api_version: int, third_key: str) -> str:
    d = atlas[lang]
    tail = suffix(lang)
    alt = "en" if lang == "ru" else "ru"
    other = suffix(alt)
    def tr(key: str) -> str:
        return escape(d[key])
    training = journey_steps(lang, case_id, version, api_id, api_version, third_key)
    ru = lang == "ru"
    journey_title = "Твой маршрут" if ru else "Your learning route"
    journey_intro = (
        "Выполняй онлайн-практики в любом порядке. Отметки хранятся в этом браузере."
        if ru else "Try browser exercises in any order. Progress is stored in this browser."
    )
    next_label, done_label, open_label = ("Дальше", "Отмечено", "Доступно") if ru else ("Next", "Checked", "Open")
    portfolio_label = "Собрать портфолио" if ru else "Build your portfolio"
    route_start = "Начать" if ru else "Start"
    route_progress = "Твой прогресс" if ru else "Your progress"
    journey_items = "".join(
        f'<li class="atlas-journey-step" data-atlas-step="{escape(key)}">'
        f'<a href="{escape(href)}" data-step-link>{escape(title_ru if ru else title_en)}</a>'
        f'<small data-step-state-label hidden>{escape(open_label)}</small></li>'
        for key, href, title_en, title_ru in training
    )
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
  <meta name="author" content="ssrjkk">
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
          <a class="ac-button" href="qa-path{tail}.html" data-atlas-start
             data-path="qa-path{tail}.html" data-start="{tr('start')}" data-flow-start="{escape(route_start)}" data-continue="{tr('continue')}"
             data-finish="portfolio{tail}.html" data-finish-label="{escape(portfolio_label)}">{tr('start')} →</a>
          <a href="#atlas">{tr('browse')} ↓</a>
        </div>
      </div>
      <section class="atlas-progress" aria-labelledby="atlas-progress-title"
               data-case-one="{escape(case_id)}-v{version}" data-case-two="{escape(api_id)}-v{api_version}" data-case-three="{escape(third_key)}">
        <h2 id="atlas-progress-title" class="ac-kicker">{escape(route_progress)}</h2>
        <p><strong data-progress-count>0 / {len(training)}</strong> <span>{tr('checked')}</span></p>
        <progress value="0" max="{len(training)}" aria-labelledby="atlas-progress-title"></progress>
        <small>{tr('local')}</small>
      </section>
    </section>
    <section id="journey" class="atlas-journey" data-atlas-journey aria-labelledby="atlas-journey-title"
             data-next="{escape(next_label)}" data-done="{escape(done_label)}" data-open="{escape(open_label)}">
      <h2 id="atlas-journey-title">{escape(journey_title)}</h2>
      <p>{escape(journey_intro)}</p>
      <ol>{journey_items}</ol>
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
  <footer class="project-credit"><a href="https://github.com/ssrjkk" rel="author">by ssrjkk</a></footer>
</body>
</html>
"""
