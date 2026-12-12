"""Build static, localized Academy exercises from reviewed fixture data."""
from __future__ import annotations

import json
import shutil
from html import escape
from pathlib import Path

from scripts.academy_atlas import atlas_html, journey_steps, practice_journey, progress_not_saved, read_atlas, shell_header
from scripts.academy_career import build_career
from scripts.academy_ml import build_ml_practice
from scripts.academy_offline_assignments import (
    build_ml_evaluation_lab,
    build_ml_threshold_capstone,
    build_qa_capstone,
    build_qualix_lab,
    build_web3_finality_lab,
    build_web3_reconciliation_capstone,
)
from scripts.academy_portfolio import build_portfolio
from scripts.academy_qa_lab import build_qa_lab
from scripts.academy_qa_path import build_qa_path
from scripts.academy_web3 import build_web3_practice

ROOT = Path(__file__).resolve().parent.parent
BASE = "https://ssrjkk.github.io/agent-skills/"
LANGUAGES = ("en", "ru")


def read_course(root: Path) -> dict:
    course = json.loads((root / "academy" / "qa.json").read_text(encoding="utf-8"))
    if course.get("schema") != 1 or course.get("id") != "qa-checkout-01" or type(course.get("version")) is not int or course["version"] < 1:
        raise ValueError("unsupported Academy course schema or id")
    rows = course["fixture"]
    if ([row["id"] for row in rows] != ["below", "boundary", "above"]
            or any(type(row[k]) is not int or row[k] < 0 for row in rows
                   for k in ("subtotal", "expected_shipping", "actual_shipping"))
            or rows[0]["subtotal"] + 1 != rows[1]["subtotal"]
            or rows[1]["subtotal"] + 1 != rows[2]["subtotal"]
            or [row["expected_shipping"] != row["actual_shipping"] for row in rows] != [False, True, False]):
        raise ValueError("invalid boundary-value exercise fixture")
    for lang in LANGUAGES:
        localized = course[lang]
        if localized.keys() != course["en"].keys() or any(
            not isinstance(v, str) or not v.strip()
            for key, value in localized.items() for v in (value if key in {"columns", "steps", "report"} else [value])
        ) or any(not isinstance(localized[k], list) or len(localized[k]) != n for k, n in (
            ("columns", 3), ("steps", 3), ("report", 9)
        )):
            raise ValueError(f"invalid translation: {lang}")
    return course


def render(course: dict, lang: str, atlas: dict) -> str:
    d = course[lang]
    alt = "ru" if lang == "en" else "en"
    link = "qa.html" if lang == "en" else "qa.ru.html"
    alt_link = "qa.ru.html" if lang == "en" else "qa.html"
    def text(key: str) -> str:
        return escape(d[key])
    def money(value: int) -> str:
        separator = " " if lang == "ru" else ","
        return f"{value:,}".replace(",", separator) + " ₽"
    table = "".join(
        f'<tr><th scope="row">{money(row["subtotal"])}</th><td>{money(row["expected_shipping"])}</td>'
        f'<td>{money(row["actual_shipping"])}</td></tr>' for row in course["fixture"]
    )
    choices = "".join(
        f'<label class="ac-choice"><input type="radio" name="basket" value="{row["id"]}" '
        f'data-fails="{str(row["expected_shipping"] != row["actual_shipping"]).lower()}"> '
        f'{money(row["subtotal"])}</label>' for row in course["fixture"]
    )
    report = d["report"]
    markdown = f"# {report[0]}\n\n{d['fixture_label']}: {course['id']} v{course['version']}.\n"
    markdown += "".join(f"\n## {report[i]}\n{report[i + 1]}\n" for i in range(1, 9, 2))
    markdown += "\n| " + " | ".join(d["columns"]) + " |\n| --- | --- | --- |\n"
    for row in course["fixture"]:
        values = (money(row[k]) for k in ("subtotal", "expected_shipping", "actual_shipping"))
        markdown += "| " + " | ".join(values) + " |\n"
    messages = escape(json.dumps({key: d[key] for key in ("none", "wrong", "correct", "restore", "local_error", "done")}, ensure_ascii=False))
    columns = "".join(f'<th scope="col">{escape(col)}</th>' for col in d["columns"])
    steps = "".join(f'<li>{escape(step)}</li>' for step in d["steps"])
    return f"""<!doctype html>
<html lang="{lang}" data-fixed-lang="{lang}">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="description" content="{text('intro')}">
  <meta name="theme-color" content="#101410">
  <link rel="icon" href="academy-icon.svg" type="image/svg+xml">
  <title>{text('title')} · Agent Skills Academy</title>
  <link rel="canonical" href="{BASE}academy/{link}">
  <link rel="alternate" hreflang="{lang}" href="{BASE}academy/{link}">
  <link rel="alternate" hreflang="{alt}" href="{BASE}academy/{alt_link}">
  <link rel="stylesheet" href="../style.css">
  <link rel="stylesheet" href="academy.css">
  <script src="../site.js" defer></script>
  <script src="academy.js" defer></script>
</head>
<body class="ac-body">
  <a class="skip-link" href="#practice">{text('start')}</a>
  {shell_header(atlas, lang, "qa")}
  <main class="ac-shell">
    <section class="ac-hero" aria-labelledby="page-title">
      <p class="ac-kicker">{text('label')}</p>
      <h1 id="page-title">{text('title')}</h1>
      <p class="ac-lede">{text('intro')}</p>
      <a class="ac-button" href="#practice">{text('start')} ↓</a>
      <p class="ac-meta">{text('privacy')}</p>
    </section>
    <section class="ac-workbench" id="practice" aria-labelledby="evidence">
      <aside class="ac-sidebar">
        <p class="ac-kicker">{text('brand')}</p>
        <ol>{steps}</ol>
        <p id="qa-progress">{text('pending')}</p>
        <a href="../roadmaps/qa.html">{text('route')} →</a>
      </aside>
      <div class="ac-case">
        <h2 id="evidence">{text('table_title')}</h2>
        <p>{text('rule')}</p>
        <table aria-labelledby="evidence"><thead><tr>{columns}</tr></thead><tbody>{table}</tbody></table>
        <noscript><p>{text('noscript')}</p></noscript>
        <form hidden data-qa-case="{course['id']}-v{course['version']}" data-messages="{messages}"
              data-report="{escape(markdown)}">
          <fieldset><legend>{text('question')}</legend>{choices}</fieldset>
          <button class="ac-button" type="submit">{text('submit')}</button>
          <p id="qa-feedback" role="status" aria-live="polite"></p>
          <button class="ac-download" type="button" hidden>{text('export')}</button>
        </form>
        <section class="ac-next">
          <h2>{text('resources')}</h2><p>{text('resource_text')}</p>
          <p><a href="{'qa-api.ru.html' if lang == 'ru' else 'qa-api.html'}">{'Следующая практика: регрессия API' if lang == 'ru' else 'Next practice: API regression'} →</a></p>
          <a href="../skills/test-driven-development.html">Test-driven development →</a>
        </section>
      </div>
    </section>
  </main>
</body>
</html>
"""


def build_api_practice(destination: Path, source: Path, course: dict, atlas: dict) -> tuple[str, int]:
    lesson = json.loads((source / "academy" / "qa-api.json").read_text(encoding="utf-8"))
    if lesson.get("schema") != 1 or lesson.get("id") != "qa-shipping-api-02" or type(lesson.get("version")) is not int:
        raise ValueError("unsupported API practice version")
    if lesson["en"].keys() != lesson["ru"].keys():
        raise ValueError("invalid API practice schema or localization")
    if any(not isinstance(v, str) or not v.strip() for lang in LANGUAGES for v in lesson[lang].values()):
        raise ValueError("API practice strings must not be empty")

    for variant, field in (("observed", "actual_shipping"), ("corrected", "expected_shipping")):
        body = {
            "schema": 1, "case_id": course["id"], "version": course["version"],
            "cases": [{"subtotal_rub": row["subtotal"], "shipping_rub": row[field]} for row in course["fixture"]],
        }
        (destination / f"qa-api-{variant}.json").write_text(json.dumps(body, indent=2) + "\n", encoding="utf-8")

    for lang in LANGUAGES:
        d = {key: escape(value) for key, value in lesson[lang].items()}
        messages = escape(json.dumps({**lesson[lang], "not_saved": progress_not_saved(lang)}, ensure_ascii=False))
        suffix = ".ru" if lang == "ru" else ""
        alt_suffix = "" if lang == "ru" else ".ru"
        alt = "en" if lang == "ru" else "ru"
        body = f"""<!doctype html>
<html lang="{lang}" data-fixed-lang="{lang}">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="description" content="{d['intro']}">
  <meta name="theme-color" content="#101410">
  <link rel="icon" href="academy-icon.svg" type="image/svg+xml">
  <title>{d['title']} · Agent Skills Academy</title>
  <link rel="canonical" href="{BASE}academy/qa-api{suffix}.html">
  <link rel="alternate" hreflang="{lang}" href="{BASE}academy/qa-api{suffix}.html">
  <link rel="alternate" hreflang="{alt}" href="{BASE}academy/qa-api{alt_suffix}.html">
  <link rel="stylesheet" href="../style.css">
  <link rel="stylesheet" href="academy.css">
  <script src="../site.js" defer></script>
  <script src="academy-api.js" defer></script>
</head>
<body class="ac-body">
  <a class="skip-link" href="#practice">{d['submit']}</a>
  {shell_header(atlas, lang, "qa-api")}
  <main class="ac-shell ac-api">
    <section class="ac-hero">
      <p class="ac-kicker">{d['label']}</p>
      <h1>{d['title']}</h1>
      <p class="ac-lede">{d['intro']}</p>
      <p class="ac-meta">{d['privacy']}</p>
    </section>
    <section class="ac-workbench" id="practice">
      <aside class="ac-sidebar"><p>{d['rule']}</p>
        <a href="qa-api-observed.json">{d['observed']} ↗</a><br>
        <a href="qa-api-corrected.json">{d['corrected']} ↗</a>
      </aside>
      <div class="ac-case">
        <p><a href="qa{suffix}.html">← {d['lab']}</a></p>
        <form hidden data-api-practice="{lesson['id']}-v{lesson['version']}" data-messages="{messages}">
          <label for="api-expected">{d['expected']}</label>
          <input id="api-expected" type="number" min="0" max="99999" step="1" inputmode="numeric" required>
          <button class="ac-button" type="submit">{d['submit']}</button>
        </form>
        <p id="api-status" role="status" aria-live="polite">{d['idle']}</p>
        <div id="api-results" class="ac-api-results"></div>
        <pre><code>assert response["shipping_rub"] == expected_rub</code></pre>
        <p><a href="qa-design{suffix}.html">{'Следующая практика: тест-дизайн' if lang == 'ru' else 'Next practice: test design'} →</a></p>
        <p><a href="qa-lab{suffix}.html">{'Запусти свои тесты: локальная QA-лаборатория' if lang == 'ru' else 'Run your own tests in the local QA lab'} →</a></p>
        <a href="https://github.com/ssrjkk/qualix/blob/4b095ef1109e707256c86a305596e746330f2725/tests/conftest.py">{d['resource']} ↗</a>
      </div>
    </section>
  </main>
</body>
</html>
"""
        (destination / f"qa-api{suffix}.html").write_text(body, encoding="utf-8")
    shutil.copyfile(source / "assets" / "academy-api.js", destination / "academy-api.js")
    return lesson["id"], lesson["version"]


def build_academy(output: Path, source: Path = ROOT) -> bool:
    if not (source / "academy" / "qa.json").exists():
        return False
    course = read_course(source)
    atlas = read_atlas(source)
    dest = output / "academy"
    dest.mkdir(parents=True, exist_ok=True)
    for lang in LANGUAGES:
        filename = "qa.html" if lang == "en" else "qa.ru.html"
        (dest / filename).write_text(render(course, lang, atlas), encoding="utf-8")
    for asset in ("academy.css", "academy.js", "academy-home.js", "academy-icon.svg"):
        shutil.copyfile(source / "assets" / asset, dest / asset)
    api_id, api_version = build_api_practice(dest, source, course, atlas)
    third_key = build_qa_path(dest, source, atlas, f"{course['id']}-v{course['version']}", f"{api_id}-v{api_version}")
    for lang in LANGUAGES:
        filename = "index.html" if lang == "en" else "index.ru.html"
        content = atlas_html(atlas, lang, course["id"], course["version"], api_id, api_version, third_key)
        (dest / filename).write_text(content, encoding="utf-8")
    build_qa_lab(dest, source, atlas)
    build_qa_capstone(dest, source, atlas)
    build_qualix_lab(dest, source, atlas)
    build_ml_practice(dest, source, atlas)
    build_ml_evaluation_lab(dest, source, atlas)
    build_ml_threshold_capstone(dest, source, atlas)
    build_web3_practice(dest, source, atlas)
    build_web3_finality_lab(dest, source, atlas)
    build_web3_reconciliation_capstone(dest, source, atlas)
    build_portfolio(dest, source, atlas)
    build_career(dest, source, atlas)
    for lang in LANGUAGES:
        steps = journey_steps(lang, course["id"], course["version"], api_id, api_version, third_key)
        for key, href, *_labels in steps:
            path = dest / href
            page = path.read_text(encoding="utf-8")
            marker = "  </main>"
            if page.count(marker) != 1:
                raise ValueError(f"one closing main element required for {path.name}")
            path.write_text(page.replace(marker, practice_journey(lang, steps, key) + marker), encoding="utf-8")
    shutil.copyfile(source / "assets" / "academy-journey.js", dest / "academy-journey.js")
    return True
