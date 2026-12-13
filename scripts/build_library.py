"""Render the static Library 2.0 shell and localized metadata controls."""
from __future__ import annotations

import json
import shutil
from html import escape
from pathlib import Path

from scripts.academy_atlas import BASE, LANGUAGES, read_atlas, shell_header, suffix
from scripts.library_index import collect, write_index
from scripts.library_review import compile_reviews
from scripts.roadmap_journeys import LEVELS

UI = {
    "en": {
        "title": "Projects, guides and reference",
        "kicker": "AGENT SKILLS · LIBRARY",
        "intro": "Choose a project for your level or search for a specific tool. Roadmaps are for you; agent instructions are for your coding agent.",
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
        "title": "Проекты, гайды и справочники",
        "kicker": "AGENT SKILLS · БИБЛИОТЕКА",
        "intro": "Выбери проект по уровню или найди конкретный инструмент. Роадмапы предназначены для тебя, инструкции для агента — для твоего ИИ-помощника.",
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
REVIEW_UI = {
    "en": {
        "review": "Evidence", "ledger": "Verification log", "sources_checked": "Content reviewed",
        "examples_run": "Examples exercised", "awaiting_review": "Need review",
        "ledger_explainer": "Review notes explain what was checked. Publisher reviews compare the card to the source; an offline or simulated run does not measure live effectiveness.",
        "publisher_review": "Card checked against publisher", "show_sources": "Show reviewed external sources →",
        "ledger_unavailable": "The verification log could not load. Search is still available.",
        "review_filter_loading": "Waiting for the verification log before applying this filter.",
        "review_filter_unavailable": "This filter needs the verification log. Reset filters to search or reload the page.",
        "evidence_report": "Review notes", "show_runs": "Show exercised examples →",
        "review_filters": {"run": "Examples exercised", "reviewed": "Content reviewed", "pending": "Awaiting review", "stale": "Changed since review"},
        "link_labels": {"build": "Local target in build", "http": "External URL responded", "source": "External URL confirmed by publisher", "unchecked": "External URL not confirmed", "missing": "External URL missing"},
        "content_labels": {"pending": "Content: review pending", "reviewed": "Content: reviewed", "stale": "Content changed after review"},
        "run_labels": {"none": "Examples: not recorded", "offline": "Examples: run offline", "fixtures": "Examples: simulated inputs"},
        "effectiveness_labels": {"unmeasured": "Effectiveness not measured", "regression": "Detects a specified regression"},
    },
    "ru": {
        "review": "Проверка", "ledger": "Журнал проверок", "sources_checked": "Вычитано по содержанию",
        "examples_run": "Примеры проверены запуском", "awaiting_review": "Нужна проверка",
        "ledger_explainer": "В отчёте указано, что именно проверено. Для внешних материалов карточка сверена с первоисточником. Локальный запуск не измеряет эффективность в реальной работе.",
        "publisher_review": "Карточка сверена с первоисточником", "show_sources": "Показать сверенные внешние материалы →",
        "ledger_unavailable": "Журнал проверок не загрузился. Поиск по материалам работает.",
        "review_filter_loading": "Ждём журнал проверок, чтобы применить фильтр.",
        "review_filter_unavailable": "Для этого фильтра нужен журнал проверок. Сбросьте фильтры для поиска или обновите страницу.",
        "evidence_report": "Отчёт о проверке", "show_runs": "Показать проверенные примеры →",
        "review_filters": {"run": "Есть запуск примеров", "reviewed": "Вычитано по содержанию", "pending": "Ожидает вычитки", "stale": "Изменилось после проверки"},
        "link_labels": {"build": "Страница есть в сборке", "http": "Внешний адрес ответил", "source": "Внешний адрес подтверждён издателем", "unchecked": "Внешний адрес не подтверждён", "missing": "Внешний адрес не найден"},
        "content_labels": {"pending": "Содержание: не вычитано", "reviewed": "Содержание: вычитано", "stale": "Содержание изменилось после проверки"},
        "run_labels": {"none": "Примеры: запуск не записан", "offline": "Примеры: запуск без сети", "fixtures": "Примеры: подставные данные"},
        "effectiveness_labels": {"unmeasured": "Эффективность не измерена", "regression": "Ловит конкретную регрессию"},
    },
}

SPECIAL_DOMAINS = {
    "general": {"en": "General", "ru": "Общее"},
    "ai": {"en": "AI / ML", "ru": "AI / ML"},
    "qa": {"en": "QA", "ru": "QA"},
    "blockchain": {"en": "Blockchain / Web3", "ru": "Блокчейн / Web3"},
}


def render_journey_entrances(tracks: list[dict], lang: str) -> str:
    available = {key: [track for track in tracks if track.get("journey", {}).get("level") == key] for key in LEVELS}
    preferred = {
        "start": ("qa", "frontend", "backend", "communications"),
        "build": ("engineering", "data", "design", "mobile"),
        "advance": ("devops", "security", "database", "ai"),
    }
    heading = "С чего начать" if lang == "ru" else "Choose your starting point"
    browse = "Все маршруты уровня" if lang == "ru" else "All projects at this level"
    search = "Перейти к поиску" if lang == "ru" else "Go to search"
    entries = []
    for key, label in LEVELS.items():
        routes = available[key]
        if not routes:
            continue
        order = preferred[key]
        routes.sort(key=lambda row: (order.index(row["slug"]) if row["slug"] in order else len(order), row["slug"]))
        links = []
        for row in routes[:3]:
            j = row["journey"]
            track_name = row.get("name_ru", row["name"]) if lang == "ru" else row["name"]
            project = j["project"][lang]
            links.append(f'<li><a href="../roadmaps/{escape(row["slug"])}.html?lang={lang}">'
                         f'<strong>{escape(track_name)}</strong><span>{escape(project)}</span></a></li>')
        level_url = f"../roadmaps.html?lang={lang}#level-{key}"
        entries.append(
            f'<article class="lib-route-card" data-route-level="{key}"><h3>{escape(label[lang])}</h3>'
            f'<p>{escape(label[lang + "_detail"])}</p><ul>{"".join(links)}</ul>'
            f'<a class="lib-route-all" href="{level_url}">{browse} · {len(routes)} <span aria-hidden="true">→</span></a></article>'
        )
    if not entries:
        return ""
    return (f'<section class="lib-routes" aria-labelledby="lib-route-title"><header><h2 id="lib-route-title">{heading}</h2>'
            f'<a href="#lib-query">{search} <span aria-hidden="true">↓</span></a></header>'
            f'<div class="lib-routes-grid">{"".join(entries)}</div></section>')


def render(atlas: dict, lang: str, tracks: list[dict], rows: list[dict], evidence: dict | None = None) -> str:
    d = {**UI[lang], **REVIEW_UI[lang]}
    review = evidence or {"total": len(rows), "content_counts": {}, "run_counts": {}}
    reviewed = review["content_counts"].get("reviewed", 0)
    exercised = review["total"] - review["run_counts"].get("none", review["total"])
    waiting = review["total"] - reviewed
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
        select("review", d["review_filters"], set(d["review_filters"])),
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
    {render_journey_entrances(tracks, lang)}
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
    <section id="lib-results" tabindex="-1" hidden aria-label="{tr('search')}">
      <p id="lib-status" role="status" aria-live="polite"></p>
      <nav id="lib-pager" class="result-pager" aria-label="{tr('search')}" hidden>
        <button id="lib-prev" class="ac-download" type="button">{tr('previous')}</button>
        <span id="lib-page" role="status"></span>
        <button id="lib-more" class="ac-download" type="button">{tr('more')}</button>
      </nav>
      <ol id="lib-list"></ol>
    </section>
    <section class="lib-verification" id="verification" aria-labelledby="lib-verification-title">
      <h2 id="lib-verification-title"><span aria-hidden="true">[ ✓ ]</span> {tr('ledger')}</h2>
      <dl class="lib-verification-metrics">
        <div><dt>{tr('sources_checked')}</dt><dd>{reviewed} / {review["total"]}</dd></div>
        <div><dt>{tr('examples_run')}</dt><dd>{exercised}</dd></div>
        <div><dt>{tr('awaiting_review')}</dt><dd>{waiting}</dd></div>
      </dl>
      <p>{tr('ledger_explainer')}</p>
      <a class="lib-show-runs lib-review-link" href="?review=run#lib-results">{tr('show_runs')}</a>
      <a class="lib-review-link" href="?review=reviewed&amp;origin=external#lib-results">{tr('show_sources')}</a>
      <p id="lib-review-error" role="status" hidden>{tr('ledger_unavailable')}</p>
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
    evidence = compile_reviews(root, rows)
    (destination / "library-review.json").write_text(
        json.dumps(evidence, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8"
    )
    for lang in LANGUAGES:
        (destination / f"library{suffix(lang)}.html").write_text(render(atlas, lang, tracks, rows, evidence), encoding="utf-8")
    for name in ("library.js", "library.css"):
        shutil.copyfile(root / "assets" / name, destination / name)
    return rows
