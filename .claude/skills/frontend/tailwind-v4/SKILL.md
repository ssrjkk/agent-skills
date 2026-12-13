---
name: tailwind-v4
description: "Style with Tailwind CSS v4: smaller config, container queries, 3D transforms, and the v3 upgrade path. Use for utility-first responsive UIs."
category: frontend
tags: [tailwind, css, v4, design, styling]
models: [sonnet, opus, gpt-6, gemini-3, glm-5]
version: 1.1.0
created: 2026-05-14
updated: 2026-12-13
---
# Tailwind CSS v4

> Set up CSS-first tokens and responsive utilities, build the stylesheet, and prove the classes work in a browser.

## When to Use
- New utility-first UIs or incremental v3 migrations with a compatible browser matrix.
- A shared design system with build-time Tailwind classes and CSS custom properties.
- Stay on v3.4 if your production targets require older browsers than v4 supports. Do not treat the migration as just a CSS import change.

## Dependencies

The isolated demo pins Tailwind CSS and its CLI to 4.3.5 (tested with Node 24). The upstream v4 upgrade guide lists Safari 16.4+, Chrome 111+ and Firefox 128+ as the baseline. Check the features you actually ship in your supported browsers.

## Quick Start

In a new, empty directory:

```bash
npm init -y
npm install --save-dev --save-exact tailwindcss@4.3.5 @tailwindcss/cli@4.3.5
```

Save as `input.css`:

```css
@import "tailwindcss" source(none);
@source "./index.html";

@theme {
  --color-brand: #3730a3;
}
```

Save as `index.html`:

```html
<!doctype html>
<html lang="en">
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Adaptive tools</title>
<link rel="stylesheet" href="output.css">
<main class="mx-auto max-w-4xl space-y-6 px-4 py-8">
  <section class="@container/cards max-w-xs" aria-label="Narrow placement">
    <div class="grid grid-cols-1 gap-3 @md/cards:grid-cols-2">
      <a href="#guide" class="rounded bg-brand px-4 py-2 text-white focus-visible:outline-2 focus-visible:outline-offset-4">Read the guide</a>
      <p class="text-balance inset-shadow-sm p-2">Check sources and test the result.</p>
    </div>
  </section>
  <section class="@container/cards" aria-label="Wide placement">
    <div class="grid grid-cols-1 gap-3 @md/cards:grid-cols-2">
      <a href="#guide" class="rounded bg-brand px-4 py-2 text-white focus-visible:outline-2 focus-visible:outline-offset-4">Read the guide</a>
      <p class="text-balance inset-shadow-sm p-2">Check sources and test the result.</p>
    </div>
  </section>
  <h2 id="guide" class="font-semibold">Guide</h2>
</main>
</html>
```

Build before opening the HTML:

```bash
npx @tailwindcss/cli -i input.css -o output.css --minify
```

`@theme` generates the `bg-brand` utility from the top-level color token. `@container/cards` marks each wrapper; `@md/cards:grid-cols-2` queries the named wrapper at the default 28rem container threshold. Unlike the `md:` viewport variant, it can match the wide wrapper without matching the narrow wrapper in the same window.

## Examples

The scanner needs complete class strings. Keep a finite mapping in a registered template or JS file (e.g. add `@source "./status.js";` in this demo before using this fragment in `status.js`):

```js
const statusClass = {
  ready: "bg-emerald-700 text-white",
  paused: "bg-amber-200 text-amber-950",
};
element.className = statusClass[status] ?? "bg-slate-100 text-slate-950";
```

Do not interpolate fragments such as `bg-${color}-700`. If a dynamic value cannot be enumerated, set a validated CSS custom property and use a static utility that consumes it rather than assembling classes dynamically.

## Step-by-Step
1. Select one integration: CLI for static pages, the official Vite plugin for Vite, or the dedicated PostCSS package for a PostCSS pipeline. Keep the lockfile in the project.
2. Import Tailwind, then define named tokens with top-level `@theme`. Use regular custom properties for values that should not create utilities.
3. Let the scanner discover ordinary sources, or use explicit `@source` for ignored files/shared packages. This demo disables auto-detection to show exactly what is scanned.
4. On migration, review the browser baseline, Preflight changes, renamed defaults like `shadow-sm`, and border/ring defaults. A legacy JS config can be loaded via `@config` but is not auto-detected in v4. The official upgrade tool requires Node 20+.
5. Build production CSS and test computed styles and keyboard access. Compare size or performance only against equivalent pages and settings, not a v3/v4 version label.

## Validation
- The minified build emits `bg-brand`, `inset-shadow-sm`, and the named container rule. The build does not emit an unrelated utility from an unregistered file.
- In Chromium at 1100px, the first grid has one column and the second two; at 320px, both have one column without horizontal overflow. The brand background resolves to `rgb(55, 48, 163)`.
- Tab to the first link and check the focus outline. This demo does not verify Vite/PostCSS, v3 migration, minifier comparisons, or cross-browser compatibility.

## Troubleshooting
- **No output styles:** verify the separate CLI package is installed, build completed, and HTML links to `output.css`, not the unprocessed input.
- **Only some classes missing:** check complete class literals and `@source` paths relative to the input stylesheet. Use `@source inline("…")` for a small, intentionally forced set.
- **Wrong responsive behavior:** distinguish viewport breakpoints from container thresholds. Apply containment to the wrapper and the variant to a descendant.

## Primary Sources
- [Tailwind CLI](https://tailwindcss.com/docs/installation/tailwind-cli)
- [Theme variables](https://tailwindcss.com/docs/theme) · [Container queries](https://tailwindcss.com/docs/responsive-design#container-queries)
- [Source detection](https://tailwindcss.com/docs/detecting-classes-in-source-files)
- [V4 upgrade guide](https://tailwindcss.com/docs/upgrade-guide) · [4.3.5 release](https://github.com/tailwindlabs/tailwindcss/releases/tag/v4.3.5)
