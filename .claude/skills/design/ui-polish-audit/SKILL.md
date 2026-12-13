---
name: ui-polish-audit
description: "Audit visual hierarchy, alignment, stable sizing, focus, and UI states with reproducible browser checks."
category: design
tags: [ui-polish, design, frontend, css, visual-hierarchy, alignment, ux]
models: [sonnet, opus, gpt-6, gemini-3, glm-5]
version: 1.1.0
created: 2026-10-28
updated: 2026-12-13
author: ssrjkk
---
# UI Polish Audit

## When to Use

- Uneven cards, jittery figures, lost hierarchy, or weak focus indicators.
- Fix broken task flows before refining spacing or alignment.

## Dependencies

A current browser; no build step or remote fonts.

## Quick Start

Save the HTML as `index.html` and the CSS as `demo.css` in the same directory. Open the HTML in a browser.

```html
<!doctype html>
<html lang="en">
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>UI Polish Audit</title>
<link rel="stylesheet" href="demo.css">
<main>
  <h1>Task overview</h1>
  <div class="card-grid">
    <article class="card"><h2>Active tasks</h2><p class="metric">18</p><footer><a href="#active">See active tasks</a></footer></article>
    <article class="card"><h2>Closed tasks</h2><p>This block has longer copy: it lists only work with a confirmed outcome.</p><footer><a href="#closed">See closed tasks</a></footer></article>
  </div>
  <h2>Report</h2><p id="active">Active tasks: 18</p><p id="closed">Closed tasks: 24</p>
</main>
</html>
```

```css
*, *::before, *::after { box-sizing: border-box; }
body { margin: 0; font: 1rem/1.6 system-ui, sans-serif; color: #15201b; background: #fff; }
main { max-inline-size: 66rem; margin-inline: auto; padding: 1.25rem; }
h1 { font-size: clamp(1.75rem, 1.2rem + 2vw, 3rem); line-height: 1.15; }
:focus-visible { outline: 3px solid #1546a0; outline-offset: 3px; }

.card-grid { display: grid; gap: 1rem; grid-template-columns: repeat(auto-fit, minmax(min(100%, 19rem), 1fr)); }
.card { display: flex; flex-direction: column; padding: 1rem; border: 1px solid #657869; border-radius: .75rem; overflow-wrap: anywhere; }
.card h2 { margin-block-start: 0; text-wrap: balance; }
.card p { margin-block: 0 1rem; }
.card footer { margin-block-start: auto; }
.card a { display: inline-flex; align-items: center; min-block-size: 44px; padding-inline: .5rem; color: #1546a0; border: 1px solid transparent; }
.card a:hover { border-color: currentColor; }
.metric { font-variant-numeric: tabular-nums; }
```

## Examples

```text
Screen: task overview at 1280 CSS px.
Before: actions in neighboring cards end at different heights.
After: bottom edges align in the same grid row.
Replay: 320 CSS px, long copy, Tab and Shift+Tab.
```

```css
.numeric-column { text-align: end; font-variant-numeric: tabular-nums; }
html { scrollbar-gutter: stable; }
```

## Step-by-Step

1. Capture the URL, viewport, locale, theme, state, and steps before changing anything.
2. Check focus order, overflow, and lost information before cosmetic tweaks.
3. Align actions at the bottom of the same grid row. Do not fix text height to force alignment.
4. Reserve space for images and pending content, and record the actual transition between states.
5. Confirm the anticipated change visually and with DOM measurements. A font needs tabular figures for the CSS request to have an effect.

## Validation

- At 1280 CSS px, the controls share a bottom edge in one row. At 320 CSS px, both cards stack without horizontal scrolling.
- Tab and Shift+Tab follow document order. The focus ring is visible, and the hover border does not resize the link.
- Balanced text is not a guarantee against orphan words. This demo does not measure CLS, contrast across all states, or glyph quality.

## Troubleshooting

- Hover changes size: reserve the border in the base state.
- Alignment breaks after translation: test long strings and the grid track minimum.
- Content jumps while loading: record the real transition and find the source of the shift.

## Primary Sources

- [W3C/WAI: Focus Visible](https://www.w3.org/WAI/WCAG22/Understanding/focus-visible.html)
- [W3C/WAI: Reflow](https://www.w3.org/WAI/WCAG22/Understanding/reflow.html)
- [CSSWG: font-variant-numeric](https://drafts.csswg.org/css-fonts-4/#font-variant-numeric-prop)
- [Google: CLS](https://web.dev/articles/cls)
