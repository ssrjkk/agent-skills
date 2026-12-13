# MVP and a local regression gate

Use at Stage 3 of either conveyor once the prototype supports a decision to continue.

## Prompt

```text
Keep the chosen slice local and synthetic. Draft one verification command and a checklist with expected outputs and failure statuses.
Web path: apply a versioned migration to an empty temporary store, test it, and exercise allowed/denied fake roles. Add lint/test/build checks where applicable.
Agent path: validate the response schema; require the precise supporting source ID, or a typed refusal with no source. Make any mandatory mismatch fail the gate.
Record the local baseline version, steps to reset and one negative regression check on a temporary copy. If unrun, label it pending.
No publishing, live CI configuration, cloud services, identity providers or credentials.
Input: <PROTOTYPE CONTRACT, LOCAL VERIFICATION TOOLS>
```
