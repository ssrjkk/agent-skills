# QA capstone: an order's lifecycle

[Русская версия](README.ru.md)

The checkout exercise asked whether a price matched a written rule. Here the
same skill applies to a sequence: check whether an order may change state,
and check that a refused action leaves its state intact. This is a synthetic
local exercise, not a real checkout or a certification.

## The contract

A new order is `pending`. Actions return whether they were accepted.

| Current status | Accepted actions and next statuses |
| --- | --- |
| `pending` | `pay` → `paid`; `cancel` → `canceled` |
| `paid` | `ship` → `shipped`; `cancel` → `canceled` |
| `shipped` or `canceled` | None; these are terminal states. |

All other actions return `False` and leave the status unchanged. The same contract
applies to both implementations in this folder.

## Check, extend, and record

From this folder, with Python 3.10+ and no additional packages:

```sh
python run_lab.py --fixture regression --evidence evidence-regression.json
python run_lab.py --fixture correct --evidence evidence-correct.json
```

Run the commands separately: the first is deliberately red (exit code 1).
The correct implementation should be green (exit code 0). Read the failing
check before opening the implementation. Write down the initial state, the
action sequence, and the expected and actual results.

Add at least two original `test_*` methods inside `ContractChecks` in
[`contract_checks.py`](contract_checks.py). Consider one legal action and one
refused action not covered by the starter checks. Use a fresh `Order` per
test. Assert both the return value and the final status; do not switch
assertions by fixture name. Then rerun both fixtures with new output filenames.

Keep your checks, both JSON files, and a brief explanation of what they show.
Evidence contains local check names and outcomes only; it is not signed or
uploaded, and it does not prove mastery. Existing output files are never replaced.
