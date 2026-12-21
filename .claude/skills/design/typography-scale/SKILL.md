---
name: typography-scale
description: "Build a fluid type scale with verified sizes, readable measure, safe wrapping and steady font loading."
category: design
tags: [typography, design, css, fluid-type, clamp, accessibility, frontend]
models: [sonnet, opus, gpt-6, gemini-3, glm-5]
version: 1.0.0
created: 2026-12-21
updated: 2026-12-21
author: ssrjkk
---

# Typography Scale

> Cheap type is too many sizes, lines that run the full width of the screen, and headings that break in the middle of a word.

## Quick Start
1. Choose five to seven steps from display to caption and fix their minimum size at 320 px and maximum at 1280 px.
2. Generate fluid `clamp()` values with the Python example, paste them as custom properties in `scale.css`, and link the stylesheet from `index.html`.
3. Run the audit, then check the specimen at 320 px, 1280 px and 200 % zoom: no text below 16 px for body copy, no overflow, no orphaned words.

## When to Use
- When headings are sized ad hoc in pixels, body text is smaller than 16 px, or the same page mixes six font sizes with no system.
- When fluid `clamp()` sizing is wanted without magic numbers that break on phones or ultra-wide screens.
- When long words, URLs or translations overflow buttons and cards, or when a web font shifts the layout after load.
- For color pairs and component states see `design/ui-ux-system-pro`; for expressive display faces in a brand direction see `design/design-taste-direction`.

## Best Practices
- **Few steps, strict roles.** Keep 5–7 sizes (display, h1, h2, h3, body, small) and assign each one a job. If a new size appears, it replaces an old one; it does not join the scale.
- **Fluid between two anchors.** Use `clamp(min, intercept + slope * 100vw, max)` computed from the 320 px and 1280 px sizes: `slope = (max - min) / 960` and `intercept = min - slope * 320`. The step stays flat below 320 px and above 1280 px.
- **Root in `rem`, body at 16 px or more.** Never set `html { font-size: 62.5% }` or disable zoom; sizes in `rem` respect the user's browser setting. Small text stays at 12 px or above, and captions use a line-height around 1.45.
- **Line-height follows size.** Tight leading (1.05–1.25) for headings, 1.5–1.6 for body, and no unit larger than 1.6 for long paragraphs. Pair each step with its line-height in the same token file.
- **Measure and wrapping.** Limit running text to about 45–75 characters (`max-inline-size: 62ch`); use `text-wrap: balance` on headings, `text-wrap: pretty` on paragraphs, and `overflow-wrap: anywhere` only for URLs and identifiers. Test real long words in the languages you ship.
- **Numerals and details.** Use `font-variant-numeric: tabular-nums` for tables, timers and counters so digits do not jitter; leave `letter-spacing` alone on body text and tighten only large headings (`-0.01em` to `-0.02em`).
- **Steady font loading.** Prefer system fonts; if a web font is required, self-host it, subset it, use `font-display: swap`, preload only the face used above the fold, and tune a metric-matched fallback with `size-adjust`, `ascent-override` and `descent-override` to keep layout shift small. Do not load five weights.
- **Check zoom and reflow.** At 200 % zoom and 320 px width text must remain readable without horizontal scrolling; the scale must not clip in buttons, tabs or tables.

## Dependencies
A current browser for the specimen. The generator and audit need Python 3.10+ and no packages.

## Examples

The scale in numbers (minimum at 320 px, maximum at 1280 px):

```text
step     320 px   1280 px   line-height   use
display  40       72        1.05          one statement per page
h1       32       52        1.10          page title
h2       25       36        1.15          section title
h3       20       26        1.25          subsection or card title
body     17       19        1.60          running text, measure 45-75ch
small    14       15        1.45          captions, legal text, URLs
```

The generator that prints the CSS custom properties and audits the scale:

```python
BREAKPOINTS = (320, 1280)
STEPS = (
    # name, px at 320, px at 1280, line-height
    ("display", 40, 72, 1.05),
    ("h1", 32, 52, 1.10),
    ("h2", 25, 36, 1.15),
    ("h3", 20, 26, 1.25),
    ("body", 17, 19, 1.60),
    ("small", 14, 15, 1.45),
)


def num(value: float) -> str:
    return f"{value:.4f}".rstrip("0").rstrip(".")


def fluid(min_px: float, max_px: float, low: int = 320, high: int = 1280) -> str:
    slope = (max_px - min_px) / (high - low)
    intercept = min_px - slope * low
    return f"clamp({num(min_px / 16)}rem, {num(intercept / 16)}rem + {num(slope * 100)}vw, {num(max_px / 16)}rem)"


def size_at(name: str, width: int) -> float:
    _, low_px, high_px, _ = next(step for step in STEPS if step[0] == name)
    low, high = BREAKPOINTS
    slope = (high_px - low_px) / (high - low)
    return min(high_px, max(low_px, low_px + slope * (width - low)))


def audit() -> list[str]:
    problems: list[str] = []
    for width in (320, 768, 1280):
        sizes = [size_at(step[0], width) for step in STEPS]
        if len(set(sizes)) != len(sizes) or sizes != sorted(sizes, reverse=True):
            problems.append(f"{width}px: steps are not strictly decreasing")
    if size_at("body", 320) < 16:
        problems.append("body text falls below 16px")
    if size_at("small", 320) < 12:
        problems.append("small text falls below 12px")
    return problems


if __name__ == "__main__":
    for name, low_px, high_px, _ in STEPS:
        print(f"--text-{name}: {fluid(low_px, high_px)};")
    print("OK" if not audit() else "\n".join(audit()))
```

`scale.css`: the custom properties are the output of the generator; the rules below pair each step with its line-height, measure and wrapping.

```css
:root {
  /* Fluid steps: minimum at 320 px, maximum at 1280 px; generated by the Python example. */
  --text-display: clamp(2.5rem, 1.8333rem + 3.3333vw, 4.5rem);
  --text-h1: clamp(2rem, 1.5833rem + 2.0833vw, 3.25rem);
  --text-h2: clamp(1.5625rem, 1.3333rem + 1.1458vw, 2.25rem);
  --text-h3: clamp(1.25rem, 1.125rem + 0.625vw, 1.625rem);
  --text-body: clamp(1.0625rem, 1.0208rem + 0.2083vw, 1.1875rem);
  --text-small: clamp(0.875rem, 0.8542rem + 0.1042vw, 0.9375rem);
  --measure: 62ch;
}
*, *::before, *::after { box-sizing: border-box; }
body { margin: 0; padding: 1.25rem; font: 400 var(--text-body)/1.6 system-ui, sans-serif; color: #16202c; background: #fbfaf6; }
main { max-inline-size: 44rem; margin-inline: auto; }
h1 { font-size: var(--text-display); line-height: 1.05; letter-spacing: -0.02em; margin: 0 0 1rem; text-wrap: balance; }
.lead { font-size: var(--text-h3); line-height: 1.4; max-inline-size: 48ch; text-wrap: pretty; }
h2 { font-size: var(--text-h2); line-height: 1.15; margin: 2.5rem 0 .5rem; text-wrap: balance; }
h3 { font-size: var(--text-h3); line-height: 1.25; margin: 1.5rem 0 .35rem; }
p, li { max-inline-size: var(--measure); text-wrap: pretty; }
.url { font-family: ui-monospace, monospace; font-size: var(--text-small); overflow-wrap: anywhere; }
table { border-collapse: collapse; font-variant-numeric: tabular-nums; }
th, td { padding: .35rem 1.25rem .35rem 0; text-align: start; border-block-end: 1px solid #77839a; }
.numeric { font-variant-numeric: tabular-nums; }
.small { font-size: var(--text-small); line-height: 1.45; color: #4d5868; }
:focus-visible { outline: 3px solid #1b4fd8; outline-offset: 2px; }
```

`index.html`: the specimen uses every step once and includes a long URL, a numeric table and a caption.

```html
<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Field notes: type scale specimen</title>
<link rel="stylesheet" href="scale.css">
</head>
<body>
<main>
  <h1>Field notes from the tide gauge</h1>
  <p class="lead">A small station logs water level every ten minutes and publishes one honest chart.</p>
  <h2>What the gauge measures</h2>
  <p>Two sensors sample the same stilling well. When they disagree by more than 15 mm for three readings, the station flags the hour instead of averaging the gap away.</p>
  <h3>Flag rule</h3>
  <p>A flagged hour stays in the chart with a marker; it is never smoothed into the neighbouring readings.</p>
  <p class="url">Raw feed: https://tide.example.org/stations/north-pier/readings/2026-12-21T09-40-00Z.json</p>
  <h2>Latest readings</h2>
  <table>
    <thead><tr><th scope="col">Time (UTC)</th><th scope="col">Level, mm</th></tr></thead>
    <tbody><tr><td>09:40</td><td class="numeric">1 284</td></tr><tr><td>09:50</td><td class="numeric">1 291</td></tr></tbody>
  </table>
  <p class="small">Prototype data. The station identifier is withheld in this specimen.</p>
</main>
</body>
</html>
```

## Step-by-Step
1. Take stock of current sizes with the browser inspector; mark which ones do the same job and merge them.
2. Pick the anchors: body at 16–19 px, display as large as the content allows, 5–7 steps in total.
3. Fill the `STEPS` table with the 320 px size, the 1280 px size and a line-height; run the generator and paste the printed `--text-*` properties into `scale.css`.
4. Run `python scale.py` and require `OK`; if a step collapses or body falls below 16 px, change the numbers rather than the audit.
5. Apply the sizes through custom properties only; add `max-inline-size: var(--measure)`, `text-wrap` and `overflow-wrap` rules from the stylesheet.
6. If a web font is used, self-host it, subset it, set `font-display: swap` and a metric-matched fallback; compare a cold and a warm load for layout shift.
7. Check the specimen at 320 px, 768 px, 1280 px and 200 % zoom with the longest real strings you have; verify tabular numbers in the table.

## Validation
- The generator prints one `clamp()` line per step and `OK`; the stylesheet contains exactly those declarations.
- `size_at()` gives the minimum at 320 px and the maximum at 1280 px, and sizes strictly decrease from display to small at every tested width.
- Body text is never below 16 px and captions never below 12 px; text uses `rem`-based custom properties, so a larger browser default font size scales the page.
- Paragraphs stop at `62ch`, headings use `text-wrap: balance`, the long URL wraps without horizontal scrolling, and table digits are tabular.
- This is a static audit and a browser specimen, not a full cross-browser visual regression suite.

## Troubleshooting
- Text keeps shrinking below 16 px on phones: the `min` value is too small or `html` has a percentage font-size; fix the anchor, not individual components.
- A heading wraps to a single orphaned word: shorten the heading, lower the step or let `text-wrap: balance` do its job before adding narrow container widths.
- The layout shifts when the web font loads: add a fallback face with `size-adjust` and `ascent-override` sized to the real font, and preload only the face used above the fold.
- Digits jump in counters or tables: apply `font-variant-numeric: tabular-nums` to the numeric cells and live counters.
- A long URL or German compound breaks the card: use `overflow-wrap: anywhere` on that element only; do not enable hyphenation for every paragraph.

## Primary Sources
- [MDN: clamp()](https://developer.mozilla.org/en-US/docs/Web/CSS/clamp) · [MDN: text-wrap](https://developer.mozilla.org/en-US/docs/Web/CSS/text-wrap) · [MDN: overflow-wrap](https://developer.mozilla.org/en-US/docs/Web/CSS/overflow-wrap)
- [MDN: font-variant-numeric](https://developer.mozilla.org/en-US/docs/Web/CSS/font-variant-numeric) · [MDN: line-height](https://developer.mozilla.org/en-US/docs/Web/CSS/line-height)
- [MDN: font-display](https://developer.mozilla.org/en-US/docs/Web/CSS/@font-face/font-display) · [MDN: size-adjust](https://developer.mozilla.org/en-US/docs/Web/CSS/@font-face/size-adjust)
- [W3C/WAI: Resize Text (SC 1.4.4)](https://www.w3.org/WAI/WCAG22/Understanding/resize-text.html) · [Reflow (SC 1.4.10)](https://www.w3.org/WAI/WCAG22/Understanding/reflow.html) · [Text Spacing (SC 1.4.12)](https://www.w3.org/WAI/WCAG22/Understanding/text-spacing.html)
