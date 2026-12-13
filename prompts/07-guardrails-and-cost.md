# Policy checks and local usage accounting

Use at AI stages 4–5 to check the contract and compare a local baseline.

## Prompt

```text
Define accepted typed operations and normal invalid input cases. Deny unknown operations before dispatch and verify zero adapter calls for rejected input. Do not create attack payloads or contact a target.
For each local request record only status, duration and usage units, tagged as synthetic or measured. Omit input and source text.
Replay the same synthetic lookups with caching off/on at a fixed revision. Compare results and source IDs; label units, sample counts and the limits of the comparison.
Simulate an over-limit count to confirm the threshold decision. Compare fixed synthetic eval IDs before and after selecting a candidate; report cost, provider behavior and production drift as unverified.
Input: <LOCAL STUB CONTRACT, FIXTURE REVISION, BUDGET THRESHOLD>
```
