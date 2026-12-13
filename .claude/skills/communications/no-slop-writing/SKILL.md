---
name: no-slop-writing
description: "Use an evidence-focused editing pass on RFCs, PRDs, release notes and reviews where readers must distinguish an observation from a target or open question."
category: communications
tags: [writing, editing, quality-gate, communications, documentation, anti-slop, prd]
models: [sonnet, opus, gpt-6, gemini-3, glm-5]
created: 2026-10-28
author: ssrjkk
version: 1.1.0
updated: 2026-12-13
---
# No-Slop Writing Gate

## Quick Start

Read the example ledger before editing. Its evidence records are synthetic examples of how to structure claims, not performance or usage measurements.

```bash
python3 -m json.tool examples/review-ledger.json
```

## When to Use

Use an evidence-focused editing pass on RFCs, PRDs, release notes and reviews where readers must distinguish an observation from a target or open question.

## Step-by-Step

1. Lead with the decision, its consequence, and who needs to act. Use headings that answer a reader's question. Keep enough context for someone who did not attend the meeting.

2. Label a claim as observed, target, assumption or unknown. Link observations to a dated/result-specific artifact; give targets an acceptance method and avoid presenting them as measured.

3. Name the trade-off and failure mode at the decision point. For a recommendation, specify what evidence would change the decision; not every risk needs a numeric estimate.

4. Remove repetition and unsupported confidence first. Review potential jargon in context; preserve terms of art and quotations where precise wording matters.

## Examples

- [review-ledger.json](./examples/review-ledger.json)

```text
Observed: two fixture imports listed five errors each.
Target: list invalid rows within 2 s for a 10,000-row synthetic CSV.
Unknown: effect on real support ticket volume.
```

## Validation

Audit claim status and sources in both languages. Check units, denominators, populations and time windows in any measured result. For the sample, the 2 s target is explicitly separate from two synthetic runs.

## Troubleshooting

A phrase blacklist, capitalized token count, or information-density ratio cannot measure truth. If the evidence is absent, remove the assertion, label it as unknown, or assign a verification task.

## Sources

- [Google: writing for an audience](https://developers.google.com/tech-writing/one/audience)
- [Google: clear sentences](https://developers.google.com/tech-writing/one/clear-sentences)
