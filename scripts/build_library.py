"""Render the static Library 2.0 shell and localized metadata controls."""
from __future__ import annotations

import json
import shutil
from html import escape
from pathlib import Path

from scripts.academy_atlas import BASE, LANGUAGES, read_atlas, shell_header, suffix
from scripts.library_index import collect, write_index

UI = {
    "en": {
        "title": "Find what to learn next.",
        "kicker": "AGENT SKILLS · LIBRARY 2.0",
        "intro": "Browse existing skills, roadmaps and hands-on exercises, plus a small set of material from the original publishers. An agent instruction is not the same thing as a lesson.",
        "search": "Search all materials", "placeholder": "Try API, pytest, or regression",
        "filters": "Filter materials", "kind": "Type", "level": "Level", "language": "Material language",
        "domain": "Topic", "origin": "Source type", "all": "Any", "reset": "Clear filters", "more": "Next", "previous": "Previous",
        "open": "Open material", "checked": "Link checked", "updated": "Source updated", "minutes": "min",
        "count": "{shown} of {total} shown", "matches": "{matches} materials in the library.",
        "empty": "Nothing matches this combination.", "error": "Search is unavailable. The original sections still open above.",
        "fallback": "Browse the original sections", "fallback_intro": "These links work without JavaScript.",
        "categories": {"skills": "Agent skills", "maps": "Roadmaps", "guides": "Guides", "practice": "QA practice"},
        "kinds": {"skill": "Agent instruction", "guide": "Guide", "roadmap": "Roadmap", "practice": "Practice",
                  "conveyor": "Workflow", "course": "Course module", "video": "Video", "reference": "Reference"},
        "levels": {"beginner": "Beginner", "intermediate": "Intermediate", "advanced": "Advanced",
                   "multi": "Multiple levels", "unclassified": "Level not assigned"},
        "origins": {"library": "Agent Skills", "external": "External publisher"},
        "langs": {"en": "English", "ru": "Russian"},
    },
    "ru": {
        "title": "Что изучить дальше?",
        "kicker": "AGENT SKILLS · БИБЛИОТЕКА 2.0",
        "intro": "Здесь собраны навыки, роадмапы и практики, а также материалы от авторов первоисточников. Инструкция для агента и урок для человека отмечены отдельно.",
        "search": "Поиск по материалам", "placeholder": "Например: API, pytest, регрессия",
        "filters": "Фильтры материалов", "kind": "Тип", "level": "Уровень", "language": "Язык материала",
        "domain": "Тема", "origin": "Источник", "all": "Любой", "reset": "Сбросить фильтры", "more": "Дальше", "previous": "Назад",
        "open": "Открыть материал", "checked": "Ссылка проверена", "updated": "Источник обновлён", "minutes": "мин",
        "count": "Показано {shown} из {total}", "matches": "Всего в библиотеке: {matches}.",
        "empty": "По этой комбинации ничего не найдено.", "error": "Поиск недоступен. Исходные разделы можно открыть по ссылкам выше.",
        "fallback": "Исходные разделы", "fallback_intro": "Эти ссылки работают и без JavaScript.",
        "categories": {"skills": "Навыки для агентов", "maps": "Роадмапы", "guides": "Гайды", "practice": "Практика QA"},
        "kinds": {"skill": "Инструкция для агента", "guide": "Гайд", "roadmap": "Роадмап", "practice": "Практика",
                  "conveyor": "Рабочий процесс", "course": "Модуль курса", "video": "Видео", "reference": "Справка"},
        "levels": {"beginner": "Начальный", "intermediate": "Средний", "advanced": "Продвинутый",
                   "multi": "Несколько уровней", "unclassified": "Уровень не размечен"},
        "origins": {"library": "Agent Skills", "external": "Внешний источник"},
        "langs": {"en": "Английский", "ru": "Русский"},
    },
}
SPECIAL_DOMAINS = {
    "general": {"en": "General", "ru": "Общее"},
    "ai": {"en": "AI / ML", "ru": "AI / ML"},
    "qa": {"en": "QA", "ru": "QA"},
    "blockchain": {"en": "Blockchain / Web3", "ru": "Блокчейн / Web3"},
}


def render(atlas: dict, lang: str, tracks: list[dict], rows: list[dict]) -> str:
    d = UI[lang]
    tail = suffix(lang)
    alt = "en" if lang == "ru" else "ru"
    domains = {track["slug"]: track.get("name_ru", track["name"]) if lang == "ru" else track["name"] for track in tracks}
    domains.update({key: value[lang] for key, value in SPECIAL_DOMAINS.items()})
    for row in rows:
        domains.setdefault(row["domain"], row["domain"].replace("-", " ").title())
    used = {r["domain"] for r in rows}
    domains = {k: domains[k] for k in sorted(used, key=lambda k: domains[k].casefold())}
    rendered_labels = escape(json.dumps({**d, "domains": domains}, ensure_ascii=False))
    def tr(key: str) -> str:
        return escape(d[key])
    def select(name: str, labels: dict, available: set[str]) -> str:
        options = "".join(
            f'<option value="{escape(value)}">{escape(label)}</option>'
            for value, label in labels.items() if value in available
        )
        return (f'<label for="lib-{name}">{tr(name)}'
                f'<select id="lib-{name}" name="{name}"><option value="">{tr("all")}</option>{options}</select></label>')
    controls = (
        select("kind", d["kinds"], {r["kind"] for r in rows}),
        select("level", d["levels"], {r["level"] for r in rows}),
        select("language", d["langs"], {v for r in rows for v in r["languages"]}),
        select("domain", domains, used),
        select("origin", d["origins"], {r["origin"] for r in rows}),
    )
    known_links = [
        ("skills", "../index.html#catalog"),
        ("maps", "../roadmaps.html"),
        ("guides", "../guides.html"),
        ("practice", f"qa-path{tail}.html"),
    ]
    fallback = "".join(f'<li><a href="{href}">{escape(d["categories"][key])} →</a></li>' for key, href in known_links)
    return f"""<!doctype html>
<html lang="{lang}" data-fixed-lang="{lang}">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="description" content="{tr('intro')}">
  <meta name="theme-color" content="#080b10">
  <meta name="author" content="ssrjkk">
  <link rel="icon" href="academy-icon.svg" type="image/svg+xml">
  <title>{tr('title')} · Agent Skills Academy</title>
  <link rel="canonical" href="{BASE}library{tail}.html">
  <link rel="alternate" hreflang="{lang}" href="{BASE}library{tail}.html">
  <link rel="alternate" hreflang="{alt}" href="{BASE}library{suffix(alt)}.html">
  <link rel="stylesheet" href="../style.css">
  <link rel="stylesheet" href="academy.css">
  <link rel="stylesheet" href="library.css">
  <script src="../site.js" defer></script>
  <script src="library.js" defer></script>
</head>
<body class="ac-body">
  <a class="skip-link" href="#library">{tr('search')}</a>
  {shell_header(atlas, lang, "library")}
  <main class="ac-shell lib-shell" id="library" data-library-labels="{rendered_labels}">
    <header class="lib-intro">
      <p class="ac-kicker">{tr('kicker')}</p>
      <h1>{tr('title')}</h1>
      <p>{tr('intro')}</p>
    </header>
    <section class="lib-fallback" aria-labelledby="lib-fallback-title">
      <h2 id="lib-fallback-title">{tr('fallback')}</h2><p>{tr('fallback_intro')}</p>
      <ul>{fallback}</ul>
    </section>
    <form id="lib-controls" hidden aria-label="{tr('filters')}">
      <label for="lib-query">{tr('search')}
        <input id="lib-query" name="q" type="search" placeholder="{tr('placeholder')}" maxlength="160">
      </label>
      <div class="lib-filters">{''.join(controls)}</div>
      <button type="reset" class="lib-reset">{tr('reset')}</button>
    </form>
    <section id="lib-results" hidden aria-label="{tr('search')}">
      <p id="lib-status" role="status" aria-live="polite"></p>
      <nav id="lib-pager" class="result-pager" aria-label="{tr('search')}" hidden>
        <button id="lib-prev" class="ac-download" type="button">{tr('previous')}</button>
        <span id="lib-page" role="status"></span>
        <button id="lib-more" class="ac-download" type="button">{tr('more')}</button>
      </nav>
      <ol id="lib-list"></ol>
    </section>
  </main>
  <footer class="project-credit"><a href="https://github.com/ssrjkk" rel="author">by ssrjkk</a></footer>
</body>
</html>
"""


def build_library(output: Path, root: Path, skills: list[dict], tracks: list[dict],
                  guides: list[dict], conveyors: list[dict]) -> list[dict]:
    atlas = read_atlas(root)
    rows = collect(root, output, skills, tracks, guides, conveyors)
    destination = output / "academy"
    write_index(destination / "library-index.json", rows)
    for lang in LANGUAGES:
        (destination / f"library{suffix(lang)}.html").write_text(render(atlas, lang, tracks, rows), encoding="utf-8")
    for name in ("library.js", "library.css"):
        shutil.copyfile(root / "assets" / name, destination / name)
    return rows
