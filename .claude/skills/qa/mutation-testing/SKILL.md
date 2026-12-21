---
name: mutation-testing
description: "Measure test quality by mutating source code: run a dependency-free mutation harness, triage survived mutants and raise the mutation score."
category: qa
tags: [mutation-testing, testing, qa, python, coverage, quality-gate, unittest]
models: [sonnet, opus, gpt-6, gemini-3, glm-5]
version: 1.0.0
created: 2026-12-21
updated: 2026-12-21
author: ssrjkk
---

# Mutation Testing

> Line coverage says the test ran the code. Mutation testing says the test would have noticed if the code was wrong.

## Quick Start
1. Pick one small module with its tests; save them as `cart.py` and `test_cart.py` next to `mutate.py` from Examples.
2. Run `python mutate.py`: it swaps one operator at a time, reruns the tests against each mutant and prints every survived mutant and the mutation score.
3. For each survivor, add or tighten an assertion (usually the exact boundary) or delete the dead code, then rerun until the score clears the threshold.

## When to Use
- When coverage is high but bugs still escape: assertions exist, yet they do not check the values that matter.
- When writing tests for money, permissions, discounts, date boundaries or any branch-heavy logic that must be right.
- When reviewing a pull request's tests: run mutation testing on the changed module only, not on the whole repository.
- For general test design use `engineering/test-driven-development`; for browser flows use `qa/browser-automation`; for property-style input generation see `qa/pytest`.

## Best Practices
- **Mutation score = killed / total × 100.** A mutant is killed when at least one test fails on it, survived when every test still passes. Set an explicit threshold per module (start around 70–80 % on critical code) and fail below it; do not chase 100 % everywhere.
- **Start with changed files.** Whole-repository runs are slow; mutate the module touched by the pull request first and keep full runs for nightly jobs.
- **Mutate operators, not text.** Swap comparison and boolean operators (`>=`→`>`, `==`→`!=`, `or`→`and`, `+`→`-`) in real code tokens; skip strings, comments and log messages so the run is not flooded with noise (Python's `tokenize` gives exact token positions).
- **Add assertions, not tests.** A survivor usually means the tests call the code but never assert the boundary: `assertTrue(is_free_shipping(6000))` passes for both `>= 5000` and `> 5000`; add the exact threshold and one below it.
- **Triage every survivor.** Three verdicts: missing assertion (add it), equivalent mutant (the change cannot alter behaviour — exclude it and say why), or dead code (delete it). Never mark a survivor as accepted without one of these reasons.
- **Do not weaken tests to kill mutants.** Assert on observable behaviour, not on implementation details, otherwise refactoring breaks the suite; test names should still describe the rule.
- **Keep the harness honest.** Each mutant runs in a fresh copy with the real test command; a syntax error or import failure counts as killed by accident — inspect crashes separately from assertion failures when you can.
- **Use a mature tool for big codebases.** The harness here teaches the mechanics; for production use PIT (Java/Kotlin), Stryker (JS/TS/C#/Scala), mutmut or cosmic-ray (Python) with incremental runs and reports.

## Dependencies
Python 3.10+ for the harness; it uses only the standard library (`tokenize`, `subprocess`, `tempfile`, `unittest`). No packages and no network.

## Examples

The module under test, `cart.py`:

```python
def total(prices: list[int], discount_percent: int = 0) -> int:
    if discount_percent < 0 or discount_percent > 100:
        raise ValueError("discount must be between 0 and 100")
    subtotal = sum(prices)
    if discount_percent == 0:
        return subtotal
    return subtotal - subtotal * discount_percent // 100


def is_free_shipping(subtotal: int, member: bool) -> bool:
    return subtotal >= 5000 or member
```

A first test suite, `test_cart.py`, that looks complete but never checks the shipping threshold exactly:

```python
import unittest
from cart import is_free_shipping, total


class CartTests(unittest.TestCase):
    def test_no_discount(self):
        self.assertEqual(total([1000, 2500]), 3500)

    def test_discount(self):
        self.assertEqual(total([2000, 3000], 10), 4500)

    def test_discount_bounds(self):
        with self.assertRaises(ValueError):
            total([100], -1)
        with self.assertRaises(ValueError):
            total([100], 101)

    def test_free_shipping(self):
        self.assertTrue(is_free_shipping(6000, False))
        self.assertFalse(is_free_shipping(100, False))
        self.assertTrue(is_free_shipping(100, True))


if __name__ == "__main__":
    unittest.main()
```

The harness, `mutate.py`: it finds operator tokens with `tokenize`, builds one mutant per swap in a temporary folder, runs the tests and reports the score.

```python
from pathlib import Path
import io
import subprocess
import sys
import tempfile
import tokenize

OPERATORS = {">=": ">", "<=": "<", "==": "!=", "+": "-"}
BOOLEAN = {"or": "and", "and": "or"}
THRESHOLD = 80  # percent


def mutants(source: str) -> list[tuple[int, str]]:
    """Return (line number, changed line) for each single operator swap in code, skipping strings and comments."""
    lines = source.splitlines()
    found: list[tuple[int, str]] = []
    for token in tokenize.generate_tokens(io.StringIO(source).readline):
        old = new = None
        if token.type == tokenize.OP and token.string in OPERATORS:
            old, new = token.string, OPERATORS[token.string]
        elif token.type == tokenize.NAME and token.string in BOOLEAN:
            old, new = token.string, BOOLEAN[token.string]
        if old is None:
            continue
        row, col = token.start
        line = lines[row - 1]
        end = token.end[1] if token.end[0] == row else len(line)
        found.append((row, line[:col] + new + line[end:]))
    return found


def main() -> int:
    source = Path("cart.py").read_text(encoding="utf-8")
    tests = Path("test_cart.py").read_text(encoding="utf-8")
    all_mutants = mutants(source)
    killed = 0
    for number, changed in all_mutants:
        lines = source.splitlines()
        original = lines[number - 1]
        lines[number - 1] = changed
        with tempfile.TemporaryDirectory() as work:
            folder = Path(work)
            (folder / "cart.py").write_text("\n".join(lines) + "\n", encoding="utf-8")
            (folder / "test_cart.py").write_text(tests, encoding="utf-8")
            result = subprocess.run([sys.executable, "test_cart.py"], cwd=folder, capture_output=True, timeout=30, check=False)
        if result.returncode != 0:
            killed += 1
        else:
            print(f"survived line {number}: {original.strip()} -> {changed.strip()}")
    score = 100 * killed // len(all_mutants) if all_mutants else 100
    print(f"mutation score: {killed}/{len(all_mutants)} = {score}% (threshold {THRESHOLD}%)")
    return 0 if score >= THRESHOLD else 1


if __name__ == "__main__":
    raise SystemExit(main())
```

What the first run prints, and how to answer each survivor:

```text
survived line 11: return subtotal >= 5000 or member -> return subtotal > 5000 or member
mutation score: 3/4 = 75% (threshold 80%)

Verdict: missing assertion. Add the exact boundary to test_free_shipping:
    self.assertTrue(is_free_shipping(5000, False))
    self.assertFalse(is_free_shipping(4999, False))
Second run: mutation score: 4/4 = 100% (threshold 80%)

Other verdicts:
equivalent mutant - the change cannot alter any observable behaviour: exclude it and write down why.
dead code         - no input reaches the mutated branch: delete the branch instead of testing it.
```

## Step-by-Step
1. Choose one module and make sure its tests pass before mutating; a red suite makes every mutant look killed.
2. Run the harness on the module directory and note the score and each survived mutant.
3. For each survivor, read the mutated line and write the concrete input where the mutant's behaviour differs from the original.
4. Add or tighten an assertion for that input (exact boundary, raised error, returned value), or classify the mutant as equivalent or dead code.
5. Rerun the harness, then rerun the plain test suite to confirm the new assertions pass on the original code.
6. Raise the threshold only when the score is stable; record the score and the equivalent-mutant list in the pull request.
7. For production codebases, switch to an incremental mutation tool and run it on changed files in CI and nightly on the full package.

## Validation
- `python mutate.py` exits 1 with `mutation score: 3/4 = 75%` on the first suite and prints the survived `>=` → `>` mutant at line 11.
- After adding `is_free_shipping(5000, False)` and `is_free_shipping(4999, False)` to `test_free_shipping`, the same command prints `mutation score: 4/4 = 100%` and exits 0.
- The plain `python test_cart.py` passes both before and after mutation testing, and operators inside strings and comments are never mutated.
- The harness mutates one operator per run, uses a fresh temporary directory for every mutant and does not modify the working files.
- This is a small teaching harness, not a full mutation framework: it knows five operators and one test runner, and cannot detect equivalent mutants.

## Troubleshooting
- Every mutant survives: the tests do not run against the mutated copy; check that `test_cart.py` imports `cart` from the temporary folder (it is the working directory) and that the test command returns non-zero on failure.
- Every mutant is killed, including nonsense ones: the mutated file may be syntactically invalid; keep indentation intact (replace only the token span) and inspect a crash to tell a syntax error from a failed assertion.
- A survivor comes from a string or a log line: the harness matched text instead of a token; use `tokenize` token positions as in the example.
- The run is slow on a large module: mutate changed functions only, run tests in parallel, or switch to an incremental tool; keep full runs for nightly CI.
- A survivor is an equivalent mutant: document it in an exclusion list with a reason and one line of proof; never silence a whole module.

## Primary Sources
- [PIT mutation testing (JVM): concepts and operators](https://pitest.org/) · [PIT: quick start](https://pitest.org/quickstart/)
- [Stryker Mutator: mutant states and metrics](https://stryker-mutator.io/docs/mutation-testing-elements/mutant-states-and-metrics/) · [Stryker: JavaScript/TypeScript](https://stryker-mutator.io/docs/stryker-js/introduction/)
- [mutmut (Python mutation testing)](https://mutmut.readthedocs.io/en/latest/) · [cosmic-ray (Python)](https://cosmic-ray.readthedocs.io/en/latest/)
- [Wikipedia: Mutation testing](https://en.wikipedia.org/wiki/Mutation_testing)
