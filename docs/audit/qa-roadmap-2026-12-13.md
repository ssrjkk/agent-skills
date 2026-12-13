# QA / SDET roadmap: curriculum review

Reviewed December 13, 2026 UTC. Scope: all ten stages and both language
versions of the [QA roadmap](../roadmaps/qa.html), including the new practical
entry points. This is a curriculum review, not a certification or a measured
time-to-employment study.

## What changed

The old 12–16 week shortcut did not identify which stages to take. The first
three estimates now sum to the 9–13 week orientation range (3–5 + 3–4 + 3–4).
The range is for planning, not a result guarantee. There is a practical first
step today: the free checkout QA course. The local lab and portfolio capstone
are separately marked follow-ups. Each stage specifies a tangible result.

The shared language switch previously changed the menu to Russian but left
the full roadmap in English, or reused the separate saved skill language.
Standalone roadmaps now follow the selected site language, without changing
the separate preference used by skill lessons.

| Stage | Finding and acceptance evidence |
| --- | --- |
| 0. Test design | English called pairwise coverage “peer-to-peer”. Prioritize risky cases and leave a reproducible report and boundary matrix, not an arbitrary report quota. Compare with the [ISTQB CTFL syllabus landing page](https://istqb.org/certifications/certified-tester-foundation-level-ctfl-v4-0/). |
| 1. Technical basics | Separate the browser's cross-origin rules from authorization. Trace a synthetic request to logs and data, without attaching secrets. See [Fetch: CORS protocol](https://fetch.spec.whatwg.org/#http-cors-protocol). |
| 2. API testing | Bearer token use, the JWT format and OAuth 2.0 are not interchangeable; distinguish endpoint-specific retry behavior from HTTP method semantics. Use the same check against the recorded faulty and corrected response. See [RFC 6750](https://www.rfc-editor.org/rfc/rfc6750), [RFC 7519](https://www.rfc-editor.org/rfc/rfc7519), [RFC 6749](https://www.rfc-editor.org/rfc/rfc6749), and [HTTP idempotency](https://www.rfc-editor.org/rfc/rfc9110.html#section-9.2.2). |
| 3. pytest | Controlled setup, repeatable inputs and cleanup leave stronger evidence than a tool list alone. See the [pytest fixture docs](https://docs.pytest.org/en/stable/how-to/fixtures.html) and [parametrization docs](https://docs.pytest.org/en/stable/how-to/parametrize.html). |
| 4. Browser tests | A flake rate below 1% without repeated runs and a denominator is meaningless. Prioritize user-facing locators and retrying assertions: [locators](https://playwright.dev/python/docs/locators), [actionability](https://playwright.dev/python/docs/actionability). |
| 5. CI and reports | A red CI run blocks merge only if the check is required. Demonstrate a failing pull-request check, report artifact and passing correction. See [GitHub protected branches](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-protected-branches/about-protected-branches). |
| 6. Non-functional QA | Capture the approved test environment and workload. Separate automated accessibility findings from keyboard, focus and assistive-technology checks; a clean scanner is not full conformance. See [WCAG 2.2](https://www.w3.org/TR/WCAG22/). Security topics are defensive code review and permission regression, not offensive instructions. |
| 7. SDET | Mutation score complements coverage; require an executable template and handoff. Production observation/testing is controlled and requires an owner, impact limits and rollback. |
| 8. AI quality | A rubric can produce individual pass/fail outcomes. Aggregate over versioned cases, keep the evaluation set separate from tuning, and check judge labels against people. See [evaluation best practices](https://platform.openai.com/docs/guides/evaluation-best-practices). |
| 9. Leadership | A release note must document the decision and who owns remaining risk. Use [DORA metrics](https://dora.dev/guides/dora-metrics/) for a team/service, not individuals. |

## Verification limits

The browser regression checks all ten English and Russian stages render,
language changes also switch all three lesson destinations, and the first
course link actually opens. The three practices are covered separately:
[QA course](qa-course-2026-12-13.md) and [QA practices](qa-practices-2026-12-13.md).
The desk review did not complete every suggested project, run a real store,
or measure how long the roadmap takes for learners. The Library record
therefore does not claim an executable roadmap or measured effectiveness.
