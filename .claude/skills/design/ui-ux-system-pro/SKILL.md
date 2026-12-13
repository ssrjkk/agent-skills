---
name: ui-ux-system-pro
description: "Build a token-driven UI system with measurable color pairs, responsive sizing, and states that match component behavior."
category: design
tags: [design-system, ui, ux, typography, accessibility, tokens, css, frontend]
models: [sonnet, opus, gpt-6, gemini-3, glm-5]
version: 1.1.0
created: 2026-10-28
updated: 2026-12-13
author: ssrjkk
---
# UI/UX Design System Pro

## When to Use

- Shared color, spacing, typography, and state rules across multiple screens.
- Changing a theme without patching every individual component.

## Dependencies

A current browser; no build step or remote fonts.

## Quick Start

Save the HTML as `index.html` and the CSS as `demo.css` in the same directory. Open the HTML in a browser.

```html
<!doctype html>
<html lang="en">
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>UI/UX Design System Pro</title>
<link rel="stylesheet" href="demo.css">
<main>
  <h1>Panel actions</h1>
  <div class="actions">
    <button type="button" id="run">Run demo</button>
    <button type="button" id="export" disabled>Export unavailable in demo</button>
  </div>
  <p>This example does not save data.</p>
  <p id="status" role="status"></p>
</main>
<script>
  const run = document.querySelector("#run");
  const statusText = document.querySelector("#status");
  run.addEventListener("click", () => {
    statusText.textContent = "Demo completed.";
  });
</script>
</html>
```

```css
*, *::before, *::after { box-sizing: border-box; }
:root {
  --canvas: #ffffff;
  --ink: #17251d;
  --accent: #14532d;
  --on-accent: #ffffff;
  --focus: #1646a0;
  --space-2: .5rem;
  --space-4: 1rem;
  --radius: .5rem;
  color-scheme: light;
}
@media (prefers-color-scheme: dark) {
  :root {
    --canvas: #14221a;
    --ink: #f0fff2;
    --accent: #a6f6b9;
    --on-accent: #10231a;
    --focus: #c9daff;
    color-scheme: dark;
  }
}
body { margin: 0; color: var(--ink); background: var(--canvas); font: 1rem/1.6 system-ui, sans-serif; }
main { max-inline-size: 48rem; padding: var(--space-4); margin-inline: auto; }
h1 { font-size: clamp(1.75rem, 1.35rem + 2vw, 2.75rem); line-height: 1.2; }
.actions { display: flex; flex-wrap: wrap; gap: var(--space-4); }
button {
  min-inline-size: 44px;
  min-block-size: 44px;
  border: 1px solid var(--accent);
  border-radius: var(--radius);
  padding: var(--space-2) var(--space-4);
  background: var(--accent);
  color: var(--on-accent);
  font: inherit;
}
button:hover:not(:disabled) { text-decoration: underline; }
button:active:not(:disabled) { text-decoration-thickness: .15em; }
button:focus-visible { outline: 3px solid var(--focus); outline-offset: 3px; }
button:disabled { background: var(--canvas); color: var(--ink); border-style: dashed; }
```

## Examples

```python
import re

def contrast(foreground: str, background: str) -> float:
    # Opaque, six-digit sRGB colors only; compare before rounding.
    def luminance(color: str) -> float:
        if not re.fullmatch(r"#[0-9a-fA-F]{6}", color):
            raise ValueError("Expected #RRGGBB")
        srgb = [int(color[i:i + 2], 16) / 255 for i in (1, 3, 5)]
        r, g, b = [
            value / 12.92 if value <= 0.04045 else ((value + 0.055) / 1.055) ** 2.4
            for value in srgb
        ]
        return 0.2126 * r + 0.7152 * g + 0.0722 * b

    lighter, darker = sorted([luminance(foreground), luminance(background)], reverse=True)
    return (lighter + 0.05) / (darker + 0.05)
```

```text
Control: default, hover, focus, active, unavailable.
Request, if any: pending, success, retryable or terminal failure.
Result, if any: data, empty results, or no access.
```

Evaluate actual foreground/background pairs. This function does not handle alpha, gradients, or image backgrounds.

## Step-by-Step

1. Separate primitive values from semantic surface, text, action, and focus tokens.
2. Check actual color pairs: 4.5:1 for ordinary text, and 3:1 for large text as WCAG defines it. Compare without rounding. Essential non-text information has its own rule, including 3:1 against adjacent colors where applicable.
3. Pick 44px as a local usability goal, not the WCAG 2.2 AA minimum: criterion 2.5.8 calls for 24×24 CSS px with exceptions.
4. Separate control, request, and result states. Native disabled buttons leave the Tab sequence; visibly explain why a control is unavailable.
5. Check keyboard, both themes, narrow layouts, zoom, forced colors, and intended platform coverage.

## Validation

- The automated check measures real surface and button styles in both themes, verifies the stated color pairs, and checks the enabled button dimensions.
- At 320 and 1280 CSS px, Enter runs the demo and updates the status; the export control is disabled.
- This is a Chromium smoke test, not a screen-reader or forced-colors audit or a claim of WCAG conformance.

## Troubleshooting

- Contrast misses the threshold: fix the semantic color pair, not a single component instance.
- An error gets lost: show a helpful message near its source with a way to recover.
- A theme does not update everywhere: remove hard-coded component colors and inspect nested surfaces.

## Primary Sources

- [W3C/WAI: Contrast (Minimum)](https://www.w3.org/WAI/WCAG22/Understanding/contrast-minimum.html)
- [W3C/WAI: Non-text Contrast](https://www.w3.org/WAI/WCAG22/Understanding/non-text-contrast.html)
- [WCAG 2.2: relative luminance](https://www.w3.org/TR/WCAG22/#dfn-relative-luminance)
- [W3C/WAI: Target Size (Minimum)](https://www.w3.org/WAI/WCAG22/Understanding/target-size-minimum.html)
- [W3C/WAI: Focus Visible](https://www.w3.org/WAI/WCAG22/Understanding/focus-visible.html)
