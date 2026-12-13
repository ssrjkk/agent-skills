# QA practice review · 2026-12-13

Checked six learner-facing materials in both editions. The browser exercises use training fixtures, and the downloadable labs run offline. None of this evidence is from a real checkout, a deployment, or a live Qualix instance.

| Practice | Verification and result |
| --- | --- |
| [Delivery boundary](../academy/qa.html) | The stated rule matches just below and just above the threshold; the recorded response is wrong only at 3,000 ₽ (299 instead of 0). Chromium checks acceptance, download and reload. Fixed the report button staying available after the answer changed to an incorrect choice; restored answers now visibly select the verified row. Earlier completion can still be recorded independently of the current answer. |
| [API regression](../academy/qa-api.html) | The old fixture fails exactly one assertion, the corrected fixture passes three. Previously results for a prior input could arrive after an edit and falsely appear to validate the new input. Editing now clears feedback and invalidates the previous request; browser regression testing holds both responses until after the edit and verifies that only the latest attempt controls feedback and progress. |
| [Boundary test design](../academy/qa-design.html) | Derived 0, 1, 4, 5, 10 and 11 from the three transitions. Chromium rejects incomplete and incorrect matrices, and exports exactly six rows in each language. This verifies a test design against the supplied rule, not execution against a storefront. |
| [Local delivery lab](../academy/qa-lab.html) | Downloaded Python files match the repo sources. Running the starter gives six tests, with only `test_at_threshold` failing. Fixing the inclusive comparison gives six passes. An existing evidence filename is not overwritten. |
| [Order lifecycle capstone](../academy/qa-capstone.html) | The actual ZIP reproduces a rejected-state regression: the bad fixture permits cancellation of a shipped order; the corrected fixture leaves the state intact. A learner-added check is collected, and a report cannot overwrite previous evidence. |
| [Qualix contract lab](../academy/qualix-contract-lab.html) | From the actual ZIP, the bad JSON reports exactly three expected shape errors; the good fixture passes. Additional tests reject wrong types, invalid JSON and a source export with the wrong digest. The required fields and types were compared with the [pinned Qualix models](https://github.com/ssrjkk/qualix/blob/4b095ef1109e707256c86a305596e746330f2725/app/models/user.py#L53-L67). The upstream OpenAPI export was not regenerated. The exercise only verifies required fields and JSON types, not business rules, format constraints or server behavior. |

The journal binds each practice to its specific editable sources, including the runner, generator or fixture where applicable. Same-scope verification does not certify task mastery or production reliability.

Browser replay (includes both languages and late responses): `python scripts/check_responsive.py`. Offline replay: `python -m pytest -q tests/test_academy_qa_lab.py tests/test_academy_qa_capstone.py tests/test_academy_qualix.py`.

References: [RFC 9110 HTTP semantics](https://www.rfc-editor.org/rfc/rfc9110.html), [pytest parametrization](https://docs.pytest.org/en/stable/how-to/parametrize.html), and the [pinned Qualix source tree](https://github.com/ssrjkk/qualix/tree/4b095ef1109e707256c86a305596e746330f2725).
