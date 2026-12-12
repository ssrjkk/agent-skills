"""Build the first AI/ML practice from a synthetic holdout fixture."""
from __future__ import annotations

import json
import shutil
from html import escape
from pathlib import Path

from scripts.academy_atlas import LANGUAGES, progress_not_saved, suffix
from scripts.academy_qa_path import shell

SLUG = "ml-eval"
COPY_KEYS = frozenset(
    ["label", "title", "intro", "fixture", "method", "scope", "day", "actual", "a", "b", "mae_a", "mae_b", "question", "format", "submit", "missing", "calculation", "selection", "correct", "solution", "roadmap", "reference", "back"]
)


def read_fixture(source: Path) -> dict:
    data = json.loads((source / "academy" / f"{SLUG}.json").read_text(encoding="utf-8"))
    if not isinstance(data, dict) or type(data.get("schema")) is not int or data["schema"] != 1 or data.get("id") != "ml-mae-01":
        raise ValueError("unsupported ML exercise schema")
    rows = data.get("rows")
    if not isinstance(rows, list) or len(rows) != 3 or any(
        not isinstance(row, list) or len(row) != 3 or any(type(v) is not int or not 0 <= v <= 999 for v in row)
        for row in rows
    ):
        raise ValueError("expected three rows of whole order counts")
    sums = [sum(errors) for errors in absolute_errors(rows)]
    if sums[0] == sums[1] or any(total % len(rows) for total in sums):
        raise ValueError("exercise requires a unique winner and integer MAEs")
    for lang in LANGUAGES:
        localized = data.get(lang)
        if not isinstance(localized, dict) or localized.keys() != COPY_KEYS or any(
            not isinstance(v, str) or not v.strip() for v in localized.values()
        ):
            raise ValueError(f"invalid ML exercise localization: {lang}")
    return data


def absolute_errors(rows: list[list[int]]) -> list[list[int]]:
    return [[abs(row[column] - row[0]) for row in rows] for column in (1, 2)]


def render(atlas: dict, data: dict, lang: str) -> str:
    raw = data[lang]
    d = {key: escape(value) for key, value in raw.items()}
    tail = suffix(lang)
    cols = "".join(f'<th scope="col">{d[k]}</th>' for k in ("day", "actual", "a", "b"))
    rows = "".join(
        f'<tr><th scope="row">{i}</th>' + "".join(f"<td>{v}</td>" for v in row) + "</tr>"
        for i, row in enumerate(data["rows"], start=1)
    )
    errors = absolute_errors(data["rows"])
    maes = [sum(series) // len(series) for series in errors]
    winner = "a" if maes[0] < maes[1] else "b"
    workings = "".join(
        f'<li>{d[f"mae_{key}"]}: ({" + ".join(map(str, series))}) ÷ {len(series)} = {answer}</li>'
        for key, series, answer in zip(("a", "b"), errors, maes, strict=True)
    )
    feedback = {key: raw[key] for key in ("missing", "calculation", "selection", "correct")}
    feedback["not_saved"] = progress_not_saved(lang)
    messages = escape(json.dumps(feedback, ensure_ascii=False))
    fragment = f"""
    <section class="ac-workbench" aria-labelledby="ml-data">
      <aside class="ac-sidebar">
        <p>{d['method']}</p>
        <p>{d['scope']}</p>
        <p><a href="index{tail}.html#atlas-ai">← {d['back']}</a></p>
        <p><a href="../roadmaps/ai.html">{d['roadmap']} →</a></p>
        <p><a href="ml-evaluation-lab{tail}.html">{'Локальная практика: утечка данных' if lang == 'ru' else 'Offline lab: data leakage'} →</a></p>
        <a href="https://developers.google.com/machine-learning/crash-course/linear-regression/loss?hl={lang}">{d['reference']} ↗</a>
      </aside>
      <div class="ac-case">
        <table class="ml-data"><caption id="ml-data">{d['fixture']}</caption>
          <thead><tr>{cols}</tr></thead><tbody>{rows}</tbody>
        </table>
        <form hidden class="ml-form" data-ml-exercise data-a="{maes[0]}" data-b="{maes[1]}" data-winner="{winner}" data-messages="{messages}">
          <p id="ml-format">{d['format']}</p>
          <div class="ml-inputs">
            <label>{d['mae_a']}<input name="mae-a" inputmode="numeric" maxlength="3" autocomplete="off" aria-describedby="ml-format"></label>
            <label>{d['mae_b']}<input name="mae-b" inputmode="numeric" maxlength="3" autocomplete="off" aria-describedby="ml-format"></label>
          </div>
          <fieldset><legend>{d['question']}</legend>
            <label class="ac-choice"><input type="radio" name="model" value="a"> {d['a']}</label>
            <label class="ac-choice"><input type="radio" name="model" value="b"> {d['b']}</label>
          </fieldset>
          <button type="submit" class="ac-button">{d['submit']}</button>
          <p data-ml-result role="status"></p>
        </form>
        <details data-ml-solution>
          <summary>{d['solution']}</summary>
          <ul>{workings}</ul>
          <p>{d['scope']}</p>
        </details>
      </div>
    </section>
    """
    return shell(atlas, lang, SLUG, raw, fragment, "ml-eval.js")


def build_ml_practice(destination: Path, source: Path, atlas: dict) -> None:
    data = read_fixture(source)
    for lang in LANGUAGES:
        (destination / f"{SLUG}{suffix(lang)}.html").write_text(render(atlas, data, lang), encoding="utf-8")
    shutil.copyfile(source / "assets" / "ml-eval.js", destination / "ml-eval.js")
