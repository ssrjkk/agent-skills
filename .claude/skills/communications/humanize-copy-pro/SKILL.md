---
name: humanize-copy-pro
description: "Edit stiff product, engineering or release copy into a voice that fits the reader, without changing source facts or claiming to detect authorship."
category: communications
tags: [copywriting, writing, communications, editing, bilingual, documentation, content]
models: [sonnet, opus, gpt-6, gemini-3, glm-5]
created: 2026-10-28
author: ssrjkk
version: 1.1.0
updated: 2026-12-13
---
# Humanize Copy Pro

## Quick Start

Open the bilingual before/after fixture. It is a synthetic release note, not evidence about any existing product. Python pretty-prints it without contacting a service.

```bash
python3 -m json.tool examples/release-note.json
```

## When to Use

Edit stiff product, engineering or release copy into a voice that fits the reader, without changing source facts or claiming to detect authorship.

## Step-by-Step

1. Pin the audience, channel, and decision: a release note should tell users what changes and what to do; an RFC needs rationale; an incident note needs facts, impact and the next update.

2. Before rewriting, list facts that cannot drift: names, numbers, permissions, timing, promises, conditions and negations. Preserve qualifiers like only, may, and when.

3. Put the user's outcome first and use concrete verbs. Use short sentences where they make steps easier to find, not to satisfy an arbitrary length or variance target.

4. Translate meaning and register, not word order. Keep code literals and product labels intact; check equivalents for permissions, quantities and limitations aloud or with a fluent reader.

## Examples

- [release-note.json](./examples/release-note.json)

```text
Before: Our innovative import experience improves error remediation.
After: If an import fails, it lists the first five invalid row numbers.
       The original CSV stays unchanged. Fix those rows in a copy and retry.
```

## Validation

Validate against the fact inventory and read the revision in the target medium. Both languages in the example must preserve five rows, unchanged original CSV and fixing a copy before retrying.

## Troubleshooting

Never invent a tool, warning code or benchmark to sound specific. Flag missing facts for the author. Readability signals can point to review spots; they neither identify AI nor guarantee good prose.

## Sources

- [Google Technical Writing One](https://developers.google.com/tech-writing/one)
- [Microsoft writing style](https://learn.microsoft.com/en-us/style-guide/word-choice/use-simple-words-concise-sentences)
