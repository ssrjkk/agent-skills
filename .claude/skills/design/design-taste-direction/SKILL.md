---
name: design-taste-direction
description: "Develop a distinct visual direction from a real product interaction, then check layout, contrast, and keyboard using a working specimen."
category: design
tags: [art-direction, design, typography, color-palette, branding, ui, frontend]
models: [sonnet, opus, gpt-6, gemini-3, glm-5]
version: 1.1.0
created: 2026-10-28
updated: 2026-12-13
author: ssrjkk
---

# Intentional Art Direction

> Field Ledger: a quiet sample catalogue, not a dashboard dressed as a landing page.

## Quick Start
Describe the audience and the important object before choosing colors. For this specimen: field researchers, a paper sample label, and a record they can open.

## When to Use
- When screenshots look interchangeable and the main user action is unclear.
- When palettes, fonts and decorative choices need a consistent rationale.

## Best Practices
- Take color cues from the domain, not a universal ratio or a banned hue. Verify actual foreground/background pairs.
- Use one clear focal artifact. Set visual hierarchy through type and spacing before adding effects.
- Give alternative scripts room. Test real strings, font fallback and coverage; preconnect cannot guarantee no font swap or layout shift.

## Dependencies
A current browser. The specimen has no external webfonts, JS, stock images or network calls.

## Examples
Save the specimen as `field-ledger.html` and open it in a browser. The native disclosure is the main interaction.

`field-ledger.html`

```html
<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Field Ledger</title>
  <style>
    * { box-sizing: border-box; }
    :root { color: #17261f; background: #f5efdb; font: 100%/1.5 system-ui, sans-serif; }
    body { margin: 0; }
    main { max-inline-size: 62rem; margin-inline: auto; padding: clamp(1rem, 5vw, 3rem); }
    .issue, .ref { font-family: ui-monospace, monospace; }
    .issue { overflow-wrap: anywhere; border-block-end: 1px solid #807758; padding-block-end: .5rem; }
    h1 { font: 700 clamp(2.6rem, 8vw, 6.8rem)/1 Georgia, serif; margin: 1rem 0; }
    .intro { max-inline-size: 34ch; }
    details { margin-block-start: 1rem; background: #fff9e9; border: 1px solid #807758;
      border-inline-start: .4rem solid #35664f; min-inline-size: 0; }
    summary { min-block-size: 44px; padding: .75rem 1rem; color: #204734; font-weight: 700; cursor: pointer; }
    summary:focus-visible { outline: 3px solid #204734; outline-offset: 2px; }
    .record { margin: 0; padding: .75rem 1rem 1rem; overflow-wrap: anywhere; }
    @media (min-width: 48rem) {
      .spread { display: grid; grid-template-columns: 1fr 1fr; align-items: start; gap: 2rem; }
    }
  </style>
</head>
<body>
  <main>
    <p class="issue">FIELD NOTES / ISSUE 04</p>
    <h1>Field Ledger</h1>
    <div class="spread">
      <div>
        <p class="intro">Specimens collected where the river bends around the quarry.</p>
        <p lang="ru">Полевой журнал: образцы у старого карьера.</p>
      </div>
      <details>
        <summary>Open specimen 04</summary>
        <p class="record"><span class="ref">QL–04</span> · River clay, thin ochre layer. North bank transect.</p>
      </details>
    </div>
  </main>
</body>
</html>
```

## Step-by-Step
1. Build the first screen around your product's artifact.
2. Test it at 320 CSS px with real text and keyboard.
3. Compare an alternate hierarchy with target users; write down what was easier to find rather than giving it a taste score.

## Validation
The control is at least 44px high and exposes its label. Tab focuses it; Enter opens the details; Space closes it when still focused. At 320 and 1024 CSS px it fits without horizontal overflow. Test text/background contrast and the visible focus ring separately. Human judgment of visual taste and usability remains a review task.

## Troubleshooting
If the action gets lost, move the record up before increasing accent saturation. If a localized string wraps, let the layout grow rather than clipping content.

[WCAG 2.2](https://www.w3.org/TR/WCAG22/) · [HTML details](https://html.spec.whatwg.org/multipage/interactive-elements.html#the-details-element) · [Resource hints](https://html.spec.whatwg.org/multipage/links.html#link-type-preconnect)
