# Offline Web3 lab: a receipt is not finality

[Русская версия](README.ru.md)

Read five snapshots of a **fictional** chain. Follow one simulated receipt
through an initial observation, a short reorganization, and a later inclusion.
No live chain, network, accounts, addresses, or funds are involved. Chain IDs
and block hashes here are opaque teaching labels, not real chain values.

## Rules for this exercise

1. Compare the snapshot chain ID **and** receipt chain ID to the fixture's
   expected chain ID first. If either differs, answer `wrong_chain` with
   `null` depth. Do not trust matching hashes from a different chain.
2. At the receipt height, compare the receipt's block hash to the canonical
   hash in that snapshot. If they differ, the old receipt is `orphaned` with
   depth 0. A higher head does not make that old block canonical.
3. For an included receipt, count confirmations inclusively:
   `depth = head - receipt.height + 1`. Answer `observed` below 3,
   `confirmed` at or above 3. The three-block threshold is an exercise policy,
   **not** consensus finality. The snapshots omit unrelated block heights.

## Exercise

From this folder, with Python 3.10+ and no extra packages:

```sh
python run_lab.py
```

Make a copy of `answers-template.json` named `my-answers.json`. Fill in status
and depth for each snapshot. Then run:

```sh
python run_lab.py --answers my-answers.json --evidence evidence.json
```

Exit codes: 0 = fits the fixture, 1 = an answer needs review, 2 = invalid input
or no output file could be created. Use a new evidence filename when retrying;
the runner does not overwrite files.

Write a short explanation: what made the original receipt cease to count,
why the later receipt starts counting at its new height, and what evidence a
real system would require beyond this exercise threshold. Keep that note with
the local JSON if useful. The JSON is unsigned evidence from a simulation,
not proof of a real transaction, finality, or mastery.
