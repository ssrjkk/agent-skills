# Roadmap reading and practice audit

December 13, 2026 UTC. All 20 tracks were checked stage by stage, from
the prior source revision `d97386e`. Each of the 87 stages now gives:
a primary source, a distinct guide or technical article, the actual reading
language, a localized exercise, and evidence a reader can check. That is
174 annotated reading references; repeated reading across tracks is allowed
when it serves a different exercise. Three references are in Russian and
171 in English, rather than assuming that a localized URL always delivers
a localized article.

The audit used direct HTTPS responses wherever available. The Playwright
assertions guide and AWS transactional outbox article were confirmed from
their authoritative pages via a separate index when direct automated requests
received a publisher-side 403. Canonical destinations were used in place of
redirect stubs or unavailable pages; this is a point-in-time check. Link
verification is not evidence that a learner performed the exercise.

The authored route no longer promises fixed Lighthouse/CLS scores, ATS
approval, profitable or bias-free trading, zero failure points, blanket
coverage targets or local-to-CI parity. Relevant exercises use local or
synthetic inputs; never substitute real patient records, funds or production
systems. Legal, medical and financial compliance is not certified by a tutorial.

The CI validator rejects missing blocks, unclear reading language, non-public
or unencrypted links, repeated source/guide destinations within a stage,
missing bilingual practice, and acceptance criteria that repeat the task.
The tests verify source-to-JSON-to-HTML parity for all tracks. Full track
pages include the practice and criteria even without JavaScript; list views
keep their previews short. Try core exercises in the Academy separately;
this pass does not claim that all 87 tasks were executed or that student
outcomes were measured.
