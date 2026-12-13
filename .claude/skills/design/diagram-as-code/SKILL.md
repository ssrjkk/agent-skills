---
name: diagram-as-code
description: "Write and render small Mermaid workflow and sequence diagrams with reproducible local validation."
category: design
tags: [diagrams, mermaid, c4, plantuml, architecture, workflows, visualization, docs]
models: [sonnet, opus, gpt-6, gemini-3, glm-5]
version: 1.1.0
created: 2026-10-24
updated: 2026-12-13
author: ssrjkk
---

# Diagram as Code

> Store the diagram source with the workflow it documents.

## Quick Start
Create an empty lab directory and install a pinned Mermaid CLI. It needs Chromium; if download is blocked, follow the official existing-browser guide linked below.

```bash
mkdir mermaid-review-lab
cd mermaid-review-lab
npm init -y
npm install --save-dev --save-exact @mermaid-js/mermaid-cli@12.2.0
```

## When to Use
- Use a sequence for messages across actors; use a state diagram for one object's lifecycle.
- When the question is system scope or boundaries, use a separate C4 context/container view rather than mixing abstractions into a workflow.

## Best Practices
- Name actors as they appear in the product and label decisions. A renderer validates syntax, not whether the semantics match production.
- Include accessible titles/descriptions and adjacent prose; some hosts strip SVG metadata or offer poor zoom.
- Treat diagram sources as code: render trusted input with the renderer's security defaults and don't add unreviewed remote includes.

## Dependencies
Node.js 24 recommended. This lab uses Mermaid CLI 12.2.0 and Chromium.

## Examples
Save the following Mermaid bodies exactly as `review.mmd` and `request.mmd`. These charts are separate views of a fictional document review.

`review.mmd`

```mermaid
stateDiagram-v2
    accTitle: Review lifecycle
    accDescr: A draft enters review. Requested changes reopen the draft; approval ends the review.
    [*] --> Draft
    Draft --> InReview: submit
    InReview --> Draft: request changes
    InReview --> Approved: approve
    Approved --> [*]
```

`request.mmd`

```mermaid
sequenceDiagram
    accTitle: Submitting a draft
    accDescr: The author submits a draft; the service queues complete drafts and asks for edits otherwise.
    participant Author
    participant Review as Review service
    Author->>Review: Submit draft
    alt Required fields present
        Review-->>Author: Queued
    else Required fields missing
        Review-->>Author: Correct draft
    end
```

## Step-by-Step
1. Write one question per view.
2. Save the source and render both variants.
3. Inspect the SVG and add a plain-language summary next to the rendered figure.

```bash
npx mmdc -i review.mmd -o review.svg -b white
npx mmdc -i request.mmd -o request.svg -b white
```

## Validation
Expect valid SVGs with accessible titles and descriptions. Confirm the two response paths in the sequence and the edit loop in the state chart. Check contrast/legibility in the target host and its light/dark themes before publishing.

## Troubleshooting
A diagram that renders locally might use newer syntax than a Markdown host supports. Preview there too or publish SVG with fallback text. For Chromium configuration see the official CLI guide.

[Mermaid CLI](https://github.com/mermaid-js/mermaid-cli) · [Existing browser](https://github.com/mermaid-js/mermaid-cli/blob/master/docs/already-installed-chromium.md) · [State syntax](https://mermaid.js.org/syntax/stateDiagram.html) · [Sequence syntax](https://mermaid.js.org/syntax/sequenceDiagram.html) · [C4 model](https://c4model.com/)
