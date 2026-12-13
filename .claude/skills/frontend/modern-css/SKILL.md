---
name: modern-css
description: "Use modern CSS: layout (grid/flex), custom properties, container queries, cascade layers, and responsive design. Use for maintainable styling."
category: frontend
tags: [css, grid, flexbox, custom-properties, container-queries, responsive]
models: [sonnet, opus, gpt-6, gemini-3, glm-5]
version: 1.1.0
created: 2026-09-29
updated: 2026-12-13
author: ssrjkk
---
# Modern CSS

> Build responsive components with native CSS and a usable fallback, not a bundle of viewport breakpoints.

## When to Use
- Reusable components that appear in a sidebar, main column, or embedded panel.
- Design systems that need predictable overrides, logical spacing, and support for more than one writing direction.
- Use a viewport media query for page-wide changes or user preferences (e.g. reduced motion), not to infer a component's available width.

## Dependencies

No framework or CSS build step. Use a current browser for this demo. For a production change, set your supported browser versions first and establish the single-column baseline before enabling newer features.

## Quick Start

Save this as `index.html`:

```html
<!doctype html>
<html lang="en">
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Adaptive cards</title>
<link rel="stylesheet" href="cards.css">
<main class="demo">
  <section class="slot narrow" aria-label="Narrow placement">
    <article class="card">
      <h2>Getting started</h2>
      <div><p>Start with the guide.</p><a href="#guide">Read the guide</a></div>
    </article>
  </section>
  <section class="slot" aria-label="Wide placement">
    <article class="card">
      <h2>Getting started</h2>
      <div><p>Start with the guide.</p><a href="#guide">Read the guide</a></div>
    </article>
  </section>
  <h2 id="guide">Guide</h2>
</main>
</html>
```

Save this as `cards.css` in the same directory, then open `index.html`:

```css
@layer base, components;
@layer base {
  :root { color-scheme: light dark; }
  body { font: 1rem/1.5 system-ui, sans-serif; }
  :focus-visible { outline: 2px solid currentColor; outline-offset: 3px; }
}
@layer components {
  .demo { display: grid; gap: 1rem; max-inline-size: 60rem; margin-inline: auto; }
  .slot { container: card-slot / inline-size; }
  .narrow { max-inline-size: 18rem; }
  .card {
    display: grid;
    grid-template-columns: minmax(0, 1fr);
    gap: 1rem;
    overflow-wrap: anywhere;
    padding: 1rem;
    border: 1px solid GrayText;
    border-color: color-mix(in srgb, CanvasText 50%, Canvas);
  }
  @container card-slot (inline-size >= 32rem) {
    .card { grid-template-columns: minmax(0, 1fr) minmax(0, 2fr); }
  }
}
```

Both placements share the same viewport. On a wide screen only the second card uses two columns. Below the breakpoint both cards stack. The named size query styles a **descendant**: the wrapper provides the size; it cannot change its own layout based on that size query. Inline-size containment can interfere with a wrapper that depends on its contents for its own inline size, so place it in a sized track or let it stretch.

## Examples

The inner minimum prevents a 15rem track from overflowing a host narrower than 15rem:

```css
.catalog {
  display: grid;
  gap: 1rem;
  grid-template-columns: repeat(auto-fit, minmax(min(100%, 15rem), 1fr));
}
```

Use column subgrid when sibling rows should share the parent tracks. Each row spans both tracks; unsupported browsers keep an independent two-column grid:

```css
.aligned-list {
  display: grid;
  grid-template-columns: minmax(0, 1fr) minmax(0, 2fr);
  gap: 1rem;
}
.aligned-row {
  display: grid;
  grid-column: 1 / -1;
  grid-template-columns: minmax(0, 1fr) minmax(0, 2fr);
  gap: inherit;
}
@supports (grid-template-columns: subgrid) {
  .aligned-row { grid-template-columns: subgrid; }
}
```

## Step-by-Step
1. Identify a small-width baseline and choose Grid for track alignment or Flexbox for a single axis.
2. Define component tokens with custom properties, logical sizes/spacings, and intentional text wrapping.
3. Set layer order once. For **normal** declarations, later layers beat earlier layers and unlayered styles beat all layers; for important declarations the order reverses.
4. Add a named container query for the dimensional threshold. Keep the baseline outside the query; use a fallback declaration before an optional newer value.
5. Open the component in a narrow and a wide host at the same viewport size. Retest keyboard focus, dark mode, zoom, long translated labels, and RTL before shipping.

## Validation
- At 1100px: the first card has one column, the second two. At 320px: both have one column and the document has no horizontal overflow.
- Tabbing from the start focuses the first link with a visible outline. The smoke test checks an outline, not WCAG compliance.
- The browser smoke test covers this example in Chromium only; verify required WebKit/Firefox versions separately. No stylesheet speed or accessibility claims follow from successful compilation.

## Troubleshooting
- **Query never fires:** confirm the target is a descendant of an eligible named container and inspect its actual inline size.
- **A grid overflows:** check fixed track minimums, intrinsic sizes and long strings. Use `minmax(0, 1fr)` only where a track is intended to shrink, and decide how content should wrap.
- **An override loses:** inspect cascade origin, importance and layer order before trying a more specific selector.

## Primary Sources
- [CSSWG size container queries](https://drafts.csswg.org/css-conditional-5/#size-container)
- [W3C cascade layers](https://www.w3.org/TR/css-cascade-5/#layer-order)
- [W3C Grid Level 2: subgrid](https://www.w3.org/TR/css-grid-2/#subgrids)
