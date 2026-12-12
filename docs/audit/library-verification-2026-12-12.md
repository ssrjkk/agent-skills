# Library verification log · 2026-12-12

The [bilingual Library](../academy/library.html#verification) has an evidence row for every one of its 189 materials. This is not a claim that 189 materials were reviewed:

- 181 internal targets are present in the generated site. Of 8 external Library entries, 7 had reachable destinations and 1 was confirmed by its publisher in the [dated link audit](materials-2026-12-12.json). A historic destination check does not establish current availability, fragment validity, or advice quality.
- 5 entries have a technical review and sample runs: pytest and Jest without a live service, plus Structured Output, Prompt Caching, and LLM Evals with deterministic examples or simulated provider responses.
- 184 entries do not yet have an active content review. The specified regression checks show which local failures are detected; they are not measurements of production quality, cost, latency, or general effectiveness.

The source manifest is [academy/reviews.json](../../academy/reviews.json). For now, review records cover local skills, not curated external resources. Each record points to a report, declares the kind and scope of evidence, and binds both language editions to their reviewed text hashes. Use `scripts.library_review.text_hash` when recording a **new** review. A change to either edition makes the entry stale and suppresses its active execution/efficacy badges until it is re-reviewed. Never refresh a hash as a substitute for that review.

The site build emits `academy/library-review.json` independently from the search index; search and pagination remain available if that file cannot load. Tests assert generated coverage, distinguish external-link checks from content review, and verify that Windows line endings do not expire reviews but a substantive edit in either edition does.
