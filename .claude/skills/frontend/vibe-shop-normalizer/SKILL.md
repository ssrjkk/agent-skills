---
name: vibe-shop-normalizer
description: "Cleans up storefront markup and measures layout regressions with responsive, accessible product cards; avoids blanket zero-CLS guarantees."
category: frontend
tags: [frontend, ecommerce, css, responsive, performance, testing, tailwind]
models: [sonnet, opus, gpt-6, gemini-3, glm-5]
version: 1.0.0
created: 2026-10-28
updated: 2026-10-28
author: ssrjkk
---
# Storefront Layout & DOM Cleanup

## When to Use

Use when revisions created conflicting CSS, broken DOM contracts, or product cards that jump as images load. Preserve working routes, data hooks and checkout behavior. A theme change is a design choice, not a fix for layout instability.

## Quick Start

No npm project is needed for this example. Save the HTML as `index.html` and create this synthetic image beside it. Serve only the disposable folder on loopback.

```bash
cat > product.svg <<'SVG'
<svg xmlns="http://www.w3.org/2000/svg" width="240" height="240" viewBox="0 0 240 240">
  <rect x="100" y="20" width="40" height="200" rx="18" fill="#426b95"/>
  <circle cx="120" cy="120" r="48" fill="#173353"/>
</svg>
SVG
```

## Examples

<!-- catalog-quality-smoke -->
```html
<!doctype html>
<html lang="en">
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Stable catalog cards</title>
<style>
  * { box-sizing: border-box; }
  html { scrollbar-gutter: stable; }
  body { margin: 0; padding: 1rem; font: 1rem/1.5 system-ui; }
  .cards { display: grid; grid-template-columns: repeat(auto-fit, minmax(min(100%, 14rem), 1fr)); gap: 1rem; }
  article { min-inline-size: 0; border: 1px solid; padding: 1rem; }
  .photo { aspect-ratio: 1; background: #f4f5f7; }
  .photo img { display: block; width: 100%; height: 100%; object-fit: contain; }
  h2 { overflow-wrap: anywhere; }
  .price,.count { font-variant-numeric: tabular-nums; }
  .count { display: inline-block; min-inline-size: 3ch; }
</style>
<main>
  <h1>Catalog</h1>
  <p role="status">In cart: <span class="count" id="count">9</span></p>
  <div class="cards">
    <article>
      <div class="photo">
        <img src="product.svg" width="240" height="240" alt="Blue prototype watch">
      </div>
      <h2>Prototype watch</h2>
      <p class="price">$19.00</p>
      <button id="add" type="button">Add watch</button>
    </article>
    <article><h2>Replacement strap</h2><p class="price">$5.00</p></article>
  </div>
</main>
<script>
  const count = document.querySelector('#count');
  document.querySelector('#add').addEventListener('click', () => {
    count.textContent = String(Number(count.textContent) + 1);
  });
</script>
</html>
```

```bash
python -m http.server 8000 --bind 127.0.0.1
```

## Step-by-Step

1. Record the affected breakpoint, trigger and visible result before editing. Preserve route, label and checkout contracts.
2. Keep IDs unique. For duplicate-ID or leaked-template checks, use a parser or DOM rather than matching attribute strings. Diagnose overflow instead of hiding it globally.
3. Give images dimensions that match the asset and reserve media space. Let long titles wrap, reserve counter space for expected digits, and preserve browser focus indicators. Theme and card ratios are project choices.
4. Keep one authoring template and build derived copies. Remove timers at teardown; Node-only `unref()` is not browser cleanup.

## Validation

With the sample image delayed, capture both card rectangles before and after load at 320, 768 and 1280 CSS px. They should be unchanged, with no horizontal overflow. Activate Add watch by keyboard and confirm the counter changes from 9 to 10 without moving the cards or leaving focus.

## Limits and Troubleshooting

This verifies local card geometry, not field CLS. Test fonts, lazy cards, banners and dialogs on real affected routes; CLS excludes some recent-input shifts, so also compare geometry for intended interactions. Tabular digits do not prevent width changes across digit counts; reserve space for the expected range. `scrollbar-gutter` is for classic scrollbars, not a fix for every modal jump.

## References

- [Layout shift guidance](https://web.dev/articles/optimize-cls)
- [HTML ID requirements](https://html.spec.whatwg.org/multipage/dom.html#the-id-attribute)
- [CSS Overflow: scrollbar gutter](https://drafts.csswg.org/css-overflow-3/#scrollbar-gutter-property)
