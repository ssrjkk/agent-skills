# Local release and rollback rehearsal

Use at Stage 5 of the web/API conveyor. This rehearses decisions, not real GitOps synchronization or automated rollout.

## Prompt

```text
Write two immutable local IDs for baseline and candidate and define the local version selector.
Define a synthetic SLI (successful checks / total checks), its observation window and target. State how the selector handles missing data.
Replay passing and failing traces: select candidate on pass, re-select baseline on fail or missing data. Verify the chosen revision and its expected read result.
Output trigger → check → local action → verification, plus the trace and outcome. No deployment, traffic, cluster, cloud accounts or credentials. Leave production SLO and on-call unverified.
Input: <LOCAL VERSIONS, SYNTHETIC TRACE AND TARGET>
```
