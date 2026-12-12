"""Build the bilingual, client-only practice portfolio."""
from __future__ import annotations

import shutil
from html import escape
from pathlib import Path

from scripts.academy_atlas import BASE, LANGUAGES, shell_header, suffix

COPY = {
    "en": {
        "title": "Practice portfolio",
        "intro": "Turn your Academy lab reports into one Markdown summary. Include the results that passed and the ones that taught you why a check matters.",
        "local": "Files stay in this browser tab. Nothing is uploaded or saved in your account.",
        "files": "Choose JSON reports",
        "hint": "Up to 12 files, 64 KiB each. Duplicate summaries are skipped.",
        "supported": "Where to get reports",
        "preview": "What will be exported",
        "download": "Download Markdown",
        "clear": "Clear reports",
        "notice": "Only lab names, counts and results are included. Filenames, raw answers and free text are left out. This is a self-reported summary, not a certificate.",
        "fallback": "Enable JavaScript to assemble the summary locally. The original reports and lab instructions work without it.",
    },
    "ru": {
        "title": "Портфолио практик",
        "intro": "Собери отчёты Academy в один Markdown-файл. Можно включить и успешные прогоны, и те, на которых видно, зачем нужна проверка.",
        "local": "Файлы остаются в этой вкладке. Ничего не отправляется на сервер и не сохраняется в аккаунте.",
        "files": "Выбрать отчёты JSON",
        "hint": "До 12 файлов по 64 КиБ. Одинаковые сводки не повторяются.",
        "supported": "Где взять отчёты",
        "preview": "Что попадёт в файл",
        "download": "Скачать Markdown",
        "clear": "Очистить список",
        "notice": "В файл попадут только названия практик, числа и результаты. Имена файлов, исходные ответы и произвольный текст не переносятся. Это сводка по твоим отчётам, а не сертификат.",
        "fallback": "Включи JavaScript, чтобы собрать сводку в браузере. Исходные отчёты и инструкции к практикам доступны без него.",
    },
}
LABS = (
    ("career-evidence", "Career: evidence for claims", "Карьера: доказательства навыков"),
    ("qa-capstone", "QA: order lifecycle", "QA: жизненный цикл заказа"),
    ("qualix-contract-lab", "Qualix: API contract", "Qualix: контракт API"),
    ("ml-evaluation-lab", "ML: data leakage", "ML: утечка данных"),
    ("ml-threshold-capstone", "ML: decision threshold", "ML: порог решения"),
    ("web3-finality-lab", "Web3: receipts and finality", "Web3: квитанции и финальность"),
    ("web3-reconciliation-capstone", "Web3: event reconciliation", "Web3: сверка событий"),
)


def build_portfolio(dest: Path, source: Path, atlas: dict) -> None:
    shutil.copyfile(source / "assets" / "academy-portfolio.mjs", dest / "academy-portfolio.mjs")
    for lang in LANGUAGES:
        d = {key: escape(value) for key, value in COPY[lang].items()}
        tail = suffix(lang)
        alt = "ru" if lang == "en" else "en"
        labs = "".join(f'<li><a href="{slug}{tail}.html">{ru if lang == "ru" else en}</a></li>'
                       for slug, en, ru in LABS)
        (dest / f"portfolio{tail}.html").write_text(f"""<!doctype html>
<html lang="{lang}" data-fixed-lang="{lang}">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="description" content="{d['intro']}">
  <title>{d['title']} · Agent Skills Academy</title>
  <link rel="canonical" href="{BASE}portfolio{tail}.html">
  <link rel="alternate" hreflang="{lang}" href="{BASE}portfolio{tail}.html">
  <link rel="alternate" hreflang="{alt}" href="{BASE}portfolio{suffix(alt)}.html">
  <link rel="icon" href="academy-icon.svg" type="image/svg+xml">
  <link rel="stylesheet" href="../style.css">
  <link rel="stylesheet" href="academy.css">
  <script src="../site.js" defer></script>
  <script type="module" src="academy-portfolio.mjs"></script>
</head>
<body class="ac-body">
  <a class="skip-link" href="#portfolio">{d['title']}</a>
  {shell_header(atlas, lang, "portfolio")}
  <main class="ac-shell ac-capstone" id="portfolio">
    <header class="ac-hero">
      <p class="ac-kicker">ACADEMY · PORTFOLIO</p>
      <h1>{d['title']}</h1>
      <p class="ac-lede">{d['intro']}</p>
      <p>{d['local']}</p>
    </header>
    <section class="ac-case" data-portfolio hidden aria-labelledby="portfolio-preview">
      <h2 id="portfolio-preview">{d['preview']}</h2>
      <p><label for="portfolio-files">{d['files']}</label></p>
      <input id="portfolio-files" class="ac-portfolio-files" type="file" multiple accept=".json,application/json"
        aria-describedby="portfolio-hint">
      <p id="portfolio-hint">{d['hint']}</p>
      <p role="status"></p>
      <ul></ul>
      <button type="button" class="ac-button" data-export disabled>{d['download']}</button>
      <button type="button" class="ac-download" data-clear disabled>{d['clear']}</button>
      <p>{d['notice']}</p>
    </section>
    <noscript><p class="ac-case">{d['fallback']}</p></noscript>
    <section class="ac-case">
      <h2>{d['supported']}</h2>
      <ul>{labs}</ul>
    </section>
  </main>
</body>
</html>
""", encoding="utf-8")
