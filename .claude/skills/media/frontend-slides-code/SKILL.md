---
name: frontend-slides-code
description: "Build a self-contained keyboard-ready HTML deck with working navigation and print layout."
category: media
tags: [slides, presentations, media, frontend, html, css, svg]
models: [sonnet, opus, gpt-6, gemini-3, glm-5]
version: 1.1.0
created: 2026-10-28
updated: 2026-12-13
author: ssrjkk
---

# Frontend Slides as Code

> One file; no framework or network dependency.

## Quick Start
Save the example as `index.html` and open it directly in a browser.

## When to Use
- For an internal talk, a workshop, or a deck with local technical diagrams.
- When browser and print behavior need separate checks.

## Best Practices
- Use native labeled controls and no auto-advance. Don't intercept Space used by native buttons or keyboard navigation inside editable controls.
- Use real headings and a status region; don't hide useful information in screenshots.
- Keep print pagination separate from visibility on screen.

## Dependencies
Current browser. PDF export uses browser printing, not a network converter.

## Examples
This two-slide specimen handles arrow keys, button activation, direct hashes and print. The layout can reflow instead of forcing a fixed aspect ratio at small widths.

`index.html`

```html
<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Queue lab</title>
<style>
  body { margin: 0; font: 1rem/1.5 system-ui, sans-serif; color: #172645; background: #eef3f8; }
  main, nav { max-width: 54rem; margin: 1rem auto; padding: 1rem; }
  .slide { background: white; padding: clamp(1rem, 5vw, 4rem); border: 1px solid #627493; }
  h2 { font-size: clamp(1.75rem, 5vw, 3rem); overflow-wrap: anywhere; }
  button { min-height: 44px; }
  :focus-visible { outline: 3px solid #173f80; }
  @page { size: A4 landscape; margin: 15mm; }
  @media print {
    body { background: white; }
    nav { display: none; }
    main { max-width: none; padding: 0; margin: 0; }
    .slide, .slide[hidden] { display: block !important; break-after: page; border: 0; }
    .slide:last-child { break-after: auto; }
  }
</style>
</head>
<body>
<main aria-label="Queue lab slides">
  <section class="slide" id="slide-1" aria-labelledby="title-1">
    <h2 id="title-1">Produce one message</h2>
    <p>Record the job ID before acknowledging the request.</p>
  </section>
  <section class="slide" id="slide-2" aria-labelledby="title-2" hidden>
    <h2 id="title-2">Consume one message</h2>
    <p>Check if the job already ran before recording the result.</p>
  </section>
</main>
<nav aria-label="Slide controls">
  <button id="previous">Previous slide</button>
  <button id="next">Next slide</button>
  <span id="status" role="status"></span>
</nav>
<script>
  const slides = [...document.querySelectorAll(".slide")];
  const status = document.querySelector("#status");
  let active = 0;

  function show(index, updateUrl = true) {
    active = Math.max(0, Math.min(slides.length - 1, index));
    slides.forEach((slide, i) => { slide.hidden = i !== active; });
    status.textContent = `Slide ${active + 1} of ${slides.length}`;
    if (updateUrl) history.replaceState(null, "", "#" + slides[active].id);
  }
  function fromHash() {
    show(slides.findIndex((s) => "#" + s.id === location.hash), false);
  }
  document.querySelector("#previous").addEventListener("click", () => show(active - 1));
  document.querySelector("#next").addEventListener("click", () => show(active + 1));
  window.addEventListener("hashchange", fromHash);
  window.addEventListener("keydown", (event) => {
    if (event.defaultPrevented || event.altKey || event.ctrlKey ||
        event.metaKey || event.shiftKey || event.target.closest?.("input, textarea, select, [contenteditable]")) return;
    if (event.key === "ArrowLeft" || event.key === "ArrowRight") {
      event.preventDefault();
      show(active + (event.key === "ArrowRight" ? 1 : -1));
    }
  });
  fromHash();
</script>
</body>
</html>
```

## Step-by-Step
1. Open both slides through controls and arrow keys.
2. Open `#slide-2` directly and try an invalid hash.
3. Print the whole deck and check both pages.

## Validation
Expected: invalid hash falls back to slide 1; controls remain keyboard-accessible; print contains both slides and no navigation. Long slides may require manual content splitting on a target printer.

## Troubleshooting
If a hidden slide is absent from PDF, check print CSS explicitly overrides `hidden`. If shortcuts affect form controls, narrow the key listener.

[WAI carousel functionality](https://www.w3.org/WAI/tutorials/carousels/functionality/) · [Print CSS](https://developer.mozilla.org/en-US/docs/Web/CSS/Guides/Media_queries/Printing)
