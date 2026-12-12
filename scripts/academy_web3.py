"""Build a read-only Web3 exercise without real accounts or transaction calls."""
from __future__ import annotations

import json
import shutil
from html import escape
from pathlib import Path

from scripts.academy_atlas import LANGUAGES, progress_not_saved, suffix
from scripts.academy_qa_path import shell

SLUG = "web3-receipts"
OUTCOMES = {None: "unverified", 0: "failed", 1: "success"}
COPY = {
    "label", "title", "intro", "method", "caution", "record", "block", "status", "unset", "unverified",
    "failed", "success", "submit", "missing", "wrong", "correct", "solution", "explain_none",
    "explain_fail", "explain_success", "back", "roadmap",
}


def read_fixture(source: Path) -> dict:
    fixture = json.loads((source / "academy" / f"{SLUG}.json").read_text(encoding="utf-8"))
    if not isinstance(fixture, dict) or type(fixture.get("schema")) is not int or fixture["schema"] != 1:
        raise ValueError("invalid Web3 fixture schema")
    rows = fixture.get("rows")
    if not isinstance(rows, list) or len(rows) != 3:
        raise ValueError("expected three mock records")
    for index, row in enumerate(rows, 1):
        if not isinstance(row, dict) or row.keys() != {"id", "block", "status"} or row["id"] != f"{index:02d}":
            raise ValueError("invalid mock record")
        block, status = row["block"], row["status"]
        if (block is not None or status is not None) and (
            type(block) is not int or block <= 0 or type(status) is not int or status not in (0, 1)
        ):
            raise ValueError("invalid mock transaction receipt")
    if {row["status"] for row in rows} != OUTCOMES.keys():
        raise ValueError("all three outcomes must appear once")
    for lang in LANGUAGES:
        copy = fixture.get(lang)
        if not isinstance(copy, dict) or copy.keys() != COPY or any(
            not isinstance(value, str) or not value.strip() for value in copy.values()
        ):
            raise ValueError(f"invalid Web3 localization: {lang}")
    return fixture


def render(atlas: dict, fixture: dict, lang: str) -> str:
    raw = fixture[lang]
    d = {k: escape(v) for k, v in raw.items()}
    rows = fixture["rows"]
    tail = suffix(lang)
    table = "".join(
        f'<tr><th scope="row">{r["id"]}</th><td>{r["block"] if r["block"] is not None else "—"}</td>'
        f'<td>{r["status"] if r["status"] is not None else "—"}</td></tr>' for r in rows
    )
    options = f'<option value="">{d["unset"]}</option>' + "".join(
        f'<option value="{value}">{d[value]}</option>' for value in OUTCOMES.values()
    )
    fields = "".join(
        f'<label>{d["record"]} {r["id"]}<select name="record-{r["id"]}" '
        f'data-outcome="{OUTCOMES[r["status"]]}">{options}</select></label>' for r in rows
    )
    feedback = {key: raw[key] for key in ("missing", "wrong", "correct")}
    feedback["not_saved"] = progress_not_saved(lang)
    messages = escape(json.dumps(feedback, ensure_ascii=False))
    explanation = {None: d["explain_none"], 0: d["explain_fail"], 1: d["explain_success"]}
    steps = "".join(f'<li><strong>{r["id"]}.</strong> {explanation[r["status"]]}</li>' for r in rows)
    fragment = f"""
    <section class="ac-workbench">
      <aside class="ac-sidebar">
        <p>{d['method']}</p>
        <p>{d['caution']}</p>
        <p><a href="index{tail}.html#atlas-web3">← {d['back']}</a></p>
        <p><a href="../roadmaps/blockchain.html">{d['roadmap']} →</a></p>
        <p><a href="web3-finality-lab{tail}.html">{'Локальная практика: квитанция и финальность' if lang == 'ru' else 'Offline lab: receipts and finality'} →</a></p>
        <a href="https://ethereum.org/developers/docs/apis/json-rpc/#eth_gettransactionreceipt"><code>eth_getTransactionReceipt</code> ↗</a>
      </aside>
      <div class="ac-case">
        <table class="ml-data">
          <thead><tr><th scope="col">{d['record']}</th><th scope="col">{d['block']}</th><th scope="col">{d['status']}</th></tr></thead>
          <tbody>{table}</tbody>
        </table>
        <form hidden class="ml-form" data-receipt-exercise data-messages="{messages}">
          <div class="receipt-inputs">{fields}</div>
          <button type="submit" class="ac-button">{d['submit']}</button>
          <p data-receipt-result role="status"></p>
        </form>
        <details data-receipt-solution>
          <summary>{d['solution']}</summary>
          <ol>{steps}</ol>
        </details>
      </div>
    </section>
    """
    return shell(atlas, lang, SLUG, raw, fragment, "web3-receipts.js")


def build_web3_practice(destination: Path, source: Path, atlas: dict) -> None:
    fixture = read_fixture(source)
    for lang in LANGUAGES:
        (destination / f"{SLUG}{suffix(lang)}.html").write_text(render(atlas, fixture, lang), encoding="utf-8")
    shutil.copyfile(source / "assets" / f"{SLUG}.js", destination / f"{SLUG}.js")
