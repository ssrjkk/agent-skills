---
name: landing-page-pro
description: "Design landing pages around a clear offer, verifiable evidence, usable actions, and measurable hypotheses."
category: design
tags: [landing-page, conversion, copywriting, typography, tailwind, frontend, design, ux]
models: [sonnet, opus, gpt-6, gemini-3, glm-5]
version: 1.1.0
created: 2026-10-28
updated: 2026-12-13
author: ssrjkk
---
# Landing Page Pro

## When to Use

- A marketing page, hero, pricing section, or conversion review.
- Start with the visitor's job before picking visual styles or animation.

## Dependencies

A current browser; no build step or remote fonts.

## Quick Start

Save the HTML as `index.html` and the CSS as `demo.css` in the same directory. Open the HTML in a browser.

```html
<!doctype html>
<html lang="en">
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Landing Page Pro</title>
<link rel="stylesheet" href="demo.css">
<a class="skip" href="#main">Skip to content</a>
<main id="main" tabindex="-1">
  <header class="hero"><h1>A checklist for launch day</h1><p>Check the primary action, mobile layout, and copy before publishing your page.</p><a class="cta" href="#checklist">Open the checklist</a></header>
  <section aria-labelledby="checklist">
    <h2 id="checklist">Three checks</h2><ol><li>Try the primary action with a keyboard.</li><li>Open the page on a narrow screen.</li><li>Confirm the source of every claim.</li></ol>
  </section>
  <details><summary>Do I need an account?</summary><p>No. The checklist is on this page.</p></details>
</main>
</html>
```

```css
*, *::before, *::after { box-sizing: border-box; }
body { margin: 0; font: 1rem/1.6 system-ui, sans-serif; color: #15201b; background: #fff; }
main { max-inline-size: 66rem; margin-inline: auto; padding: 1.25rem; }
h1 { font-size: clamp(1.75rem, 1.2rem + 2vw, 3rem); line-height: 1.15; }
:focus-visible { outline: 3px solid #1546a0; outline-offset: 3px; }

.skip { position: absolute; inset-block-start: 0; padding: .5rem; background: #fff; }
.skip:not(:focus) { clip-path: inset(50%); inline-size: 1px; block-size: 1px; padding: 0; overflow: hidden; }
.hero { padding-block: clamp(2rem, 8vw, 5rem); }
.hero p { max-inline-size: 62ch; }
.cta { display: inline-flex; align-items: center; min-block-size: 44px; padding: .5rem 1rem; border-radius: .5rem; color: #fff; background: #126039; }
.cta:hover { background: #0b4528; }
summary { cursor: pointer; min-block-size: 44px; padding: .5rem 0; }
```

## Examples

```text
Action: Open the checklist.
Audience: A team publishing its first product page.
Offer: A checklist shown on this page, no account.
Evidence: The checklist itself. Do not invent testimonials or metrics.
Hypothesis: People can identify the next step without prompting.
```

```text
Event: completed action, not every click.
Denominator: eligible sessions in the measurement window.
Segment: traffic source and device category.
Define the window, exclusions, and comparison method in advance.
```

## Step-by-Step

1. Collect the audience, offer, action, objections, and available proof in one pass.
2. Make the headline and primary action support the same argument. Give secondary links a separate purpose rather than banning them.
3. Keep verifiable proof close to the relevant claim. Never invent numbers, logos, or reviews.
4. Use links for navigation and buttons for actions. A real form needs validation, retry, and confirmation; a simple link does not.
5. For release, write accurate titles/descriptions and check language, headings, and indexing. Metadata does not guarantee ranking. Measure impact instead of inferring it from a passing build.

## Validation

- Tab reveals the skip link and focus outline. Enter activates a real CTA anchor and the native FAQ works by keyboard.
- At 320 and 1280 CSS px, the demo has no horizontal scrolling. Verify zoom and target devices separately.
- Use field data for Core Web Vitals and lab data to diagnose issues. The demo does not establish conversion uplift, search performance, or WCAG conformance.

## Troubleshooting

- Dead CTA: verify a unique matching id and a direct load of the anchor URL.
- Copy clips: remove fixed heights and try long translations.
- No confirmed testimonials: show the product or a sample output instead.

## Primary Sources

- [WHATWG: links](https://html.spec.whatwg.org/multipage/links.html)
- [WHATWG: native details](https://html.spec.whatwg.org/multipage/interactive-elements.html#the-details-element)
- [Google Search Central: title links](https://developers.google.com/search/docs/appearance/title-link)
- [Google: Web Vitals field and lab guidance](https://web.dev/articles/vitals)
- [W3C/WAI: Reflow](https://www.w3.org/WAI/WCAG22/Understanding/reflow.html)

The intake process is adapted from [landing-page-design](https://github.com/elayadesign/ai-design-skills) by elayadesign (MIT).
