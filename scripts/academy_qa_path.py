"""QA foundations route and deterministic boundary-analysis practice."""
from __future__ import annotations

import json
import shutil
from html import escape
from pathlib import Path

from scripts.academy_atlas import BASE, LANGUAGES, shell_header, suffix


def read_design(root: Path) -> dict:
    data = json.loads((root / "academy/qa-design.json").read_text(encoding="utf-8"))
    if data["schema"] != 1 or data["id"] != "qa-quantity-boundaries-03" or type(data["version"]) is not int or data["version"] < 1:
        raise ValueError("unsupported QA design fixture")
    minimum, discount, maximum = (data["rule"][key] for key in ("minimum", "discount_from", "maximum"))
    if any(type(value) is not int for value in (minimum, discount, maximum)) or not 1 <= minimum < discount - 1 < maximum - 1:
        raise ValueError("invalid boundaries")
    needed = {minimum - 1, minimum, discount - 1, discount, maximum, maximum + 1}
    values = data["candidates"]
    if any(type(q) is not int or not 0 <= q <= 100 for q in values) or values != sorted(set(values)) or not needed < set(values):
        raise ValueError("missing, duplicate or invalid boundary cases")
    if data["en"].keys() != data["ru"].keys() or any(
        not isinstance(v, str) or not v.strip() for lang in LANGUAGES for v in data[lang].values()
    ):
        raise ValueError("invalid QA design localization")
    return data


def shell(atlas: dict, lang: str, slug: str, copy: dict, fragment: str, script: str) -> str:
    tail = suffix(lang)
    alt = "en" if lang == "ru" else "ru"
    other = suffix(alt)
    return f"""<!doctype html>
<html lang="{lang}" data-fixed-lang="{lang}">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="description" content="{escape(copy['intro'])}">
  <meta name="theme-color" content="#080b10">
  <link rel="icon" href="academy-icon.svg" type="image/svg+xml">
  <title>{escape(copy['title'])} · Agent Skills Academy</title>
  <link rel="canonical" href="{BASE}{slug}{tail}.html">
  <link rel="alternate" hreflang="{lang}" href="{BASE}{slug}{tail}.html">
  <link rel="alternate" hreflang="{alt}" href="{BASE}{slug}{other}.html">
  <link rel="stylesheet" href="../style.css">
  <link rel="stylesheet" href="academy.css">
  <script src="../site.js" defer></script>
  <script src="{script}" defer></script>
</head>
<body class="ac-body">
  <a class="skip-link" href="#qa-main">{escape(copy['title'])}</a>
  {shell_header(atlas, lang, slug)}
  <main class="ac-shell" id="qa-main">
    <header class="ac-hero">
      <p class="ac-kicker">{escape(copy['label'])}</p>
      <h1>{escape(copy['title'])}</h1>
      <p class="ac-lede">{escape(copy['intro'])}</p>
    </header>
    {fragment.strip()}
  </main>
</body>
</html>
"""


def render_path(atlas: dict, lang: str, route: dict, keys: tuple[str, ...]) -> str:
    raw = route[lang]
    d = {key: escape(value) for key, value in raw.items() if isinstance(value, str)}
    tail = suffix(lang)
    lessons = ("qa", "qa-api", "qa-design")
    rows = []
    for number, (lesson, key, values) in enumerate(zip(lessons, keys, raw["units"], strict=True), 1):
        rows.append(f"""<li data-qa-unit="{escape(key)}">
          <span class="qa-unit-number">{number:02d}</span>
          <div><h2>{escape(values[0])}</h2><p>{escape(values[1])}</p>
          <p class="qa-unit-state" data-unit-state hidden></p>
          <a href="{lesson}{tail}.html" aria-label="{d['open']} {number}: {escape(values[0])}">{d['open']} {number} →</a></div></li>""")
    fragment = f"""
    <section class="qa-route" data-qa-path data-verified="{d['verified']}"
             data-baseline="{d['baseline']}" data-next="{d['next']}" data-start="{d['start']}"
             data-completed="{d['completed']}" data-capstone="qa-capstone{tail}.html">
      <div class="qa-route-overview">
        <h2 id="qa-route-progress">{d['progress']}</h2>
        <div data-qa-meter hidden>
          <p class="qa-count" data-qa-count role="status"></p>
          <progress value="0" max="{len(rows)}" aria-labelledby="qa-route-progress"></progress>
        </div>
        <p data-qa-unavailable hidden>{d['progress_unavailable']}</p>
        <noscript><p>{d['noscript']}</p></noscript>
        <a class="ac-button" data-qa-resume href="qa{tail}.html">{d['start']} →</a>
      </div>
      <ol class="qa-units">{''.join(rows)}</ol>
    </section>
    <section class="qa-route-outcomes"><h2>{d['outcomes']}</h2><p>{d['evidence']}</p><p>{d['limits']}</p><p><a href="qa-lab{tail}.html">{'Дополнительно: локальная QA-лаборатория' if lang == 'ru' else 'Optional: run the local QA lab'} →</a></p><p><a href="qa-capstone{tail}.html">{'Самостоятельный QA-проект' if lang == 'ru' else 'Independent QA capstone'} →</a></p><p><a href="qualix-contract-lab{tail}.html">{'Практикум по контракту Qualix' if lang == 'ru' else 'Qualix contract lab'} →</a></p></section>
    """
    return shell(atlas, lang, "qa-path", raw, fragment, "qa-path.js")


def render_design(atlas: dict, lang: str, design: dict, key: str) -> str:
    raw = design[lang]
    d = {k: escape(v) for k, v in raw.items()}
    tail = suffix(lang)
    options = "".join(f'<option value="{value if value != "omit" else ""}">{d[value]}</option>'
                      for value in ("omit", "rejected", "regular", "discount"))
    rows = "".join(
        f'<tr><th scope="row">{quantity}</th><td><select aria-label="{d["result"]}: {quantity}" '
        f'data-quantity="{quantity}">{options}</select></td></tr>' for quantity in design["candidates"]
    )
    messages = escape(json.dumps({k: raw[k] for k in ("count", "wrong_set", "wrong_outcome", "success", "restored", "not_saved")}, ensure_ascii=False))
    outcomes = escape(json.dumps({k: raw[k] for k in ("rejected", "regular", "discount")}, ensure_ascii=False))
    rule = design["rule"]
    fragment = f"""
    <section class="ac-workbench">
      <aside class="ac-sidebar">
        <p>{d['rule']}</p><p>{d['task']}</p><p class="ac-meta">{d['setup']}</p>
        <a href="qa-path{tail}.html">← {d['route']}</a>
      </aside>
      <div class="ac-case">
        <noscript><p>{d['rule']}</p><p>{d['task']}</p></noscript>
        <form hidden data-qa-design="{escape(key)}" data-messages="{messages}" data-outcomes="{outcomes}"
              data-minimum="{rule['minimum']}" data-discount-from="{rule['discount_from']}" data-maximum="{rule['maximum']}"
              data-title="{d['title']}" data-setup="{d['setup']}" data-rule-text="{d['rule']}"
              data-quantity-label="{d['quantity']}" data-result-label="{d['result']}">
          <table class="qa-design-table" aria-label="{d['task']}">
            <thead><tr><th scope="col">{d['quantity']}</th><th scope="col">{d['result']}</th></tr></thead>
            <tbody>{rows}</tbody>
          </table>
          <button class="ac-button" type="submit">{d['submit']}</button>
          <p id="design-status" role="status" aria-live="polite"></p>
          <button class="ac-download" type="button" hidden data-design-download>{d['export']}</button>
        </form>
      </div>
    </section>
    """
    return shell(atlas, lang, "qa-design", raw, fragment, "qa-design.js")


def build_qa_path(destination: Path, source: Path, atlas: dict, first_key: str, second_key: str) -> str:
    path = json.loads((source / "academy/qa-path.json").read_text(encoding="utf-8"))
    if path["schema"] != 1 or path["en"].keys() != path["ru"].keys() or any(
        any(not isinstance(value, str) or not value.strip() for key, value in path[lang].items() if key != "units")
        or len(path[lang]["units"]) != 3 or any(
            not isinstance(row, list) or len(row) != 2 or not all(isinstance(x, str) and x.strip() for x in row)
            for row in path[lang]["units"]
        ) for lang in LANGUAGES
    ):
        raise ValueError("invalid QA route localization")
    design = read_design(source)
    third_key = f"{design['id']}-v{design['version']}"
    for lang in LANGUAGES:
        tail = suffix(lang)
        page = render_path(atlas, lang, path, (first_key, second_key, third_key))
        (destination / f"qa-path{tail}.html").write_text(page, encoding="utf-8")
        (destination / f"qa-design{tail}.html").write_text(render_design(atlas, lang, design, third_key), encoding="utf-8")
    for name in ("qa-path.js", "qa-design.js"):
        shutil.copyfile(source / "assets" / name, destination / name)
    return third_key
