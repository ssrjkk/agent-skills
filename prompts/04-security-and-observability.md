# Defensive defaults, signals and recovery

Use at Stage 4 of the web/API conveyor after the local build passes its gate.

## Prompt

```text
Draft local contract checks for accepted/rejected typed inputs and allowed/denied fake roles. Use routine input cases, not attack procedures.
Count successes and failures, inspect a sanitized log, and verify that neither input body nor a reserved synthetic marker is logged.
Name one synthetic backup, restore it to an empty scratch location, and compare sorted row IDs and count. Record exact local steps, observed IDs, and cleanup.
Specify a bounded local replay, its sample size and limit. No load tests of real targets, live data, accounts or credentials. If a check did not run, do not call it passed.
Input: <LOCAL CONTRACT, SYNTHETIC DATA, DURATION LIMIT>
```
