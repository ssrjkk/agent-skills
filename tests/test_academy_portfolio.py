"""Validate the shipped portfolio module with real offline lab outputs."""
from __future__ import annotations

import json
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]


def test_portfolio_is_linked_and_ships_module() -> None:
    module = ROOT / "docs/academy/academy-portfolio.mjs"
    assert module.read_bytes() == (ROOT / "assets" / module.name).read_bytes()
    for tail in ("", ".ru"):
        atlas = (ROOT / f"docs/academy/index{tail}.html").read_text("utf-8")
        page = (ROOT / f"docs/academy/portfolio{tail}.html").read_text("utf-8")
        assert f'href="portfolio{tail}.html"' in atlas
        assert 'type="module" src="academy-portfolio.mjs"' in page
        assert "aria-describedby=" in page and "<noscript>" in page
        for lab in ("qa-capstone", "qualix-contract-lab", "ml-evaluation-lab", "web3-finality-lab"):
            assert f'href="{lab}{tail}.html"' in page


def test_shipped_portfolio_accepts_real_evidence_and_rejects_inconsistent_reports(tmp_path: Path) -> None:
    if not shutil.which("node"):
        pytest.skip("Node is needed to execute the browser's validator")
    answers = tmp_path / "answers.json"
    answers.write_text(json.dumps({
        "first_seen": {"status": "observed", "depth": 1},
        "after_fork": {"status": "orphaned", "depth": 0},
        "seen_again": {"status": "observed", "depth": 2},
        "threshold_reached": {"status": "confirmed", "depth": 3},
        "foreign_chain": {"status": "wrong_chain", "depth": None},
    }), "utf-8")
    cases = [
        ("qa-capstone", ("--fixture", "correct"), 0),
        ("qa-capstone", ("--fixture", "regression"), 1),
        ("qualix-contract", ("--response", "response-regression.json"), 1),
        ("ml-evaluation", ("--seed", "7"), 0),
        ("ml-threshold", ("--threshold", "50"), 0),
        ("web3-finality", ("--answers", str(answers)), 0),
        ("web3-reconciliation", (), 1),
    ]
    reports = []
    for idx, (lab, args, expected) in enumerate(cases):
        dest = tmp_path / f"{idx}.json"
        called = subprocess.run(
            [sys.executable, "run_lab.py", *args, "--evidence", str(dest)],
            cwd=ROOT / "labs" / lab, timeout=10, check=False, capture_output=True,
        )
        assert called.returncode == expected, called.stderr
        reports.append(json.loads(dest.read_text("utf-8")))
    module = ROOT / "docs/academy/academy-portfolio.mjs"
    result = subprocess.run(
        ["node", "--input-type=module", "-e", """
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
const { summarize, markdown } = await import(process.argv[1]);
const reports = JSON.parse(readFileSync(0, "utf8"));
reports[0].checks[0].id = "PRIVATE_NAME_123";
reports[2].errors[0] = "PRIVATE_NAME_123";
const rows = reports.map(summarize);
assert.deepEqual(rows.map(row => row.id), ["qa","qa","qualix","ml","ml-threshold","web3","web3-ledger"]);
assert.equal(rows[2].errors, 3);
assert.equal(rows[3].baseline, 10);
assert.equal(rows[3].valid, 13);
assert.equal(rows[3].leaked, 20);
assert.equal(rows[4].reviews, 6);
assert.equal(rows[5].passed, 5);
assert.equal(rows[6].passed, 1);
assert.equal(rows[6].total, 4);
assert.throws(() => summarize({...reports[0], passed: false}));
assert.throws(() => summarize({...reports[2], valid: true}));
assert.throws(() => summarize({...reports[5], checks: reports[5].checks.slice(1)}));
assert.throws(() => summarize({...reports[3], test_count: 21}));
assert.throws(() => summarize({...reports[4], holdout_budget_met: true}));
assert.throws(() => summarize({...reports[6], passed: true}));
assert.throws(() => summarize({format: "agent-skills-academy-progress", version: 1}));
for (const ru of [true, false]) {
  const output = markdown(rows, ru);
  assert.match(output, /100/);
  assert.match(output, ru ? /невалидный результат/ : /invalid result/);
  assert.doesNotMatch(output, /PRIVATE_NAME_123|fixture_learner/);
}
""", module.as_uri()],
        input=json.dumps(reports), text=True, capture_output=True, check=False, timeout=10,
    )
    assert result.returncode == 0, result.stderr
