"""Check that both career locales and exported portfolio records agree."""
from __future__ import annotations

import json
import shutil
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]


def test_scenario_pages_and_translations() -> None:
    copy = json.loads((ROOT / "academy/career-evidence.json").read_text("utf-8"))
    assert [(row["id"], row["expected"]) for row in copy["en"]["items"]] == [
        (row["id"], row["expected"]) for row in copy["ru"]["items"]
    ]
    for tail in ("", ".ru"):
        content = (ROOT / f"docs/academy/career-evidence{tail}.html").read_text("utf-8")
        assert content.count("data-expected=") == 4 and content.count(" required>") == 4
        assert f'href="portfolio{tail}.html"' in content
        assert f'href="career-evidence{tail}.html"' in (ROOT / f"docs/academy/index{tail}.html").read_text("utf-8")
    assert (ROOT / "docs/academy/academy-career.mjs").read_bytes() == (ROOT / "assets/academy-career.mjs").read_bytes()


def test_graded_evidence_and_portfolio_filter() -> None:
    if not shutil.which("node"):
        pytest.skip("Node is needed to execute the browser's validator")
    docs = ROOT / "docs/academy"
    r = subprocess.run(
        ["node", "--input-type=module", "-e", """
import assert from "node:assert/strict";
const {grade} = await import(process.argv[1]);
const {summarize, markdown} = await import(process.argv[2]);
const correct = ["direct","related","direct","gap"];
const pass = grade(correct, correct);
assert.equal(pass.passed, true);
const miss = grade(correct, ["direct","direct","direct","gap"]);
assert.equal(miss.passed, false);
assert.equal(miss.checks[1].passed, false);
assert.throws(() => grade(correct, ["gap"]));
const incomplete = ["direct","related","direct","gap"];
delete incomplete[1];
assert.throws(() => grade(correct, incomplete));
assert.throws(() => grade(incomplete, correct));
assert.throws(() => grade(correct, ["direct","real résumé","direct","gap"]));
assert.throws(() => summarize({...miss, passed: true}));
const row = summarize({...miss, raw_answer: "DO_NOT_EXPORT_ME"});
assert.deepEqual(row,{id:"career",passed:3,total:4});
assert.doesNotMatch(markdown([row],false), /DO_NOT_EXPORT_ME/);
assert.match(markdown([row],true), /пройдено 3 из 4/);
""", (docs / "academy-career.mjs").as_uri(), (docs / "academy-portfolio.mjs").as_uri()],
        capture_output=True, text=True, timeout=10, check=False,
    )
    assert r.returncode == 0, r.stderr
