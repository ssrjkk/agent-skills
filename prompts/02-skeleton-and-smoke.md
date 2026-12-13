# Local prototype and smoke check

Use at Stage 2 of either conveyor. The catalog exercise below is a contract example, not your prototype result.

## Prompt

```text
Propose a throwaway local implementation. Use one synthetic catalog; an agent must use a deterministic stub and read-only fixture adapter.
Provide one command that goes through the same path as a user request and checks a found record and a missing record.
For an agent also check a normal input type mismatch with zero adapter calls. Report passed/total and failed case IDs; make the command fail on a mandatory mismatch.
Run only in a disposable work directory without network or credentials. Draft DECISION.md with continue/pivot/stop and an evidence link; if not run, label the decision pending.
Input: <ONE-PAGE CONTRACT AND EXPECTED EVIDENCE>
```

## Local example from the repository root

```bash
python3 examples/conveyor-checks/run.py
```

Runs a synthetic catalog and a temporary SQLite restore, without ports or providers. A failed check exits nonzero.
