# Offline Web3 capstone: reconcile the event ledger

[Русская версия](README.ru.md)

The receipt exercise asked whether one receipt was still on the chosen chain.
This one asks what **several events, delivered more than once and across a
fork, do to a local tally**. The ledger is entirely fictional; the two
training accounts are labels, and their credits have no monetary value.
No network, keys, wallet, signatures, or transactions are involved.

## Contract

Rebuild from each complete snapshot independently. Do not carry the earlier
balance forward.

1. An event counts only if its block hash matches the canonical hash at its
   height in that snapshot. Filter before looking at event IDs.
2. Apply each canonical event ID exactly once. An identical canonical row
   delivered again changes nothing. Two different canonical payloads with the
   same ID are ambiguous: raise `ValueError` instead of counting either as a
   reliable result.
3. Sum signed `delta` values by account. Account totals must not depend on
   row order or mutate the inputs.

In the first snapshot, `demo-blue` has 6 credits. After the fork, the old
−4 event is orphaned, the new +3 event is delivered twice, and a later block
moves 2 credits between the two labels. The reconciled snapshot has 11
`demo-blue` and 2 `demo-gold` credits.

## Run, implement, and record

From the extracted directory with Python 3.10 or newer, no extra packages:

```sh
python run_lab.py --evidence evidence-before.json
```

The starter is intentionally red (exit 1). Read which checks failed. Replace
the tally in [`reconcile.py`](reconcile.py) with your own implementation.
Add at least one original `test_*` function in [`checks.py`](checks.py);
the runner discovers it automatically. Try a logical ID reused across an
orphan and canonical row, or explain another edge case you tested.

```sh
python run_lab.py --evidence evidence-after.json
```

The corrected tally and your checks should exit 0. Keep both JSON reports
with your implementation and a short explanation of the filter/deduplication
order. Use new filenames for retries. Reports are local, unsigned results
from fictional data; they do not certify a transaction, balance, or skill.
