"""Build static, localized Academy exercises from reviewed fixture data."""
from __future__ import annotations

import json
import shutil
from html import escape
from pathlib import Path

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


def render(course: dict, lang: str) -> str:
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
  <header class="ac-mast"><a href="../index.html">Agent Skills</a>
    <nav aria-label="Agent Skills">
      <a href="../index.html#catalog">{text('back')}</a>
      <a href="{alt_link}" hreflang="{alt}" lang="{alt}">{alt.upper()}</a>
    </nav>
  </header>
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
          <a href="../skills/test-driven-development.html">Test-driven development →</a>
        </section>
      </div>
    </section>
  </main>
</body>
</html>
"""


def build_academy(output: Path, source: Path = ROOT) -> bool:
    if not (source / "academy" / "qa.json").exists():
        return False
    course = read_course(source)
    dest = output / "academy"
    dest.mkdir(parents=True, exist_ok=True)
    for lang in LANGUAGES:
        filename = "qa.html" if lang == "en" else "qa.ru.html"
        (dest / filename).write_text(render(course, lang), encoding="utf-8")
    for asset in ("academy.css", "academy.js"):
        shutil.copyfile(source / "assets" / asset, dest / asset)
    return True
