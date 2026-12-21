---
name: web-performance
description: "Set Core Web Vitals budgets and audit a page for render-blocking scripts, unstable layout, lazy-loading mistakes, font preloads and third-party weight."
category: frontend
tags: [performance, web-vitals, lcp, inp, cls, loading, frontend, audit]
models: [sonnet, opus, gpt-6, gemini-3, glm-5]
version: 1.0.0
created: 2026-12-21
updated: 2026-12-21
author: ssrjkk
---

# Web Performance

> Fast is a budget, not a feeling: three numbers at the 75th percentile of real users, and markup that does not fight them.

## Quick Start
1. Write the budgets first (see Examples) and find the page's real field numbers: p75 LCP, INP and CLS for the route, split by device type.
2. Run the static weight audit on the page HTML; fix blocking head scripts, images without dimensions, missing lazy loading and font preloads without `crossorigin`.
3. Work on the metric that misses its budget, re-measure with field data after release and keep lab traces only as an explanation of causes.

## When to Use
- When a page feels slow, jumps while loading, or reacts late to clicks and typing, and the team argues from feelings instead of p75 numbers.
- When adding a hero image, web font, iframe, analytics tag or a new third-party script.
- When preparing a release gate: performance budgets per route, device class and connection type.
- For search-facing metadata and rendering checks use `frontend/vibe-seo-audit`; for image weight in product catalogs see `frontend/catalog-photo-mapper`; for interaction feel see `design/interface-motion`.

## Best Practices
- **Budgets before tools.** Core Web Vitals (p75, mobile and desktop separately): LCP ≤ 2.5 s, INP ≤ 200 ms, CLS ≤ 0.1. Supporting budgets: TTFB ≤ 0.8 s, initial-view transfer ≤ 500 KB compressed, at most three third-party origins. Field data (CrUX or your own RUM) decides whether the page passes; lab traces explain why.
- **LCP is discovered in the HTML.** The hero image or headline must be in the initial markup, not injected by JavaScript. Do not lazy-load the LCP image: mark it `fetchpriority="high"` and preload it only if it is not discoverable otherwise. Serve modern formats at the displayed size with `srcset`.
- **Reserve layout space.** Every image, video, iframe and ad slot gets `width` and `height` (or `aspect-ratio`), so late content cannot push what the user is reading. Web fonts use `font-display: swap` (or `optional`) plus a metric-matched fallback with `size-adjust`.
- **INP is about yielding.** Keep event handlers short; break long work into tasks and yield with `scheduler.yield()` or `setTimeout`, defer non-urgent work, avoid layout thrash in handlers, and update the UI immediately on press before heavy computation.
- **Lazy-load below the fold only.** `loading="lazy"` on images and iframes that are off-screen at load; never on the first screen's hero. In long lists consider `content-visibility: auto` with `contain-intrinsic-size`.
- **Defer what is not needed for first paint.** Head scripts need `defer`, `async` or `type="module"`; non-critical CSS is split or loaded with a media query; analytics and chat widgets load after interaction or idle time.
- **Count third parties.** Each external origin costs DNS, TLS and main-thread time. Remove, defer or self-host tags that do not earn their place; preconnect only to origins that are actually used early.
- **Measure, then fix the largest cause.** One lab run under throttled CPU and network, plus field data before and after, beats a list of guesses. Re-measure after every release; performance regressions come back silently.
- **Do not trade accessibility or privacy for speed.** No `user-scalable=no`, no clickjacking of content behind fake loaders, no third-party fonts or scripts added without a privacy review.

## Dependencies
A current browser for the specimen and DevTools or Lighthouse for lab traces. Field data comes from the Chrome UX Report or your RUM. The static audit needs Python 3.10+ and no packages.

## Examples

Budgets to write down before touching code:

```text
Core Web Vitals at the 75th percentile of real users (mobile and desktop measured separately):
LCP  <= 2.5 s    largest contentful paint: hero image, headline, video poster or background
INP  <= 200 ms   every interaction, including opening menus, typing in filters and toggling tabs
CLS  <= 0.1      unexpected layout shift across the whole visit
Supporting budgets: TTFB <= 0.8 s; transfer of the initial view <= 500 KB compressed; <= 3 third-party origins.
Field data decides pass/fail; lab traces only explain the cause.
```

The static weight audit: exit code 1 lists each finding with its line number; a clean page prints `Static weight audit OK` and a one-line summary.

```python
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlparse
import sys


class WeightAudit(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.in_head = False
        self.problems: list[str] = []
        self.origins: set[str] = set()
        self.images = 0
        self.prioritized = 0

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        a = {name: (value or "") for name, value in attrs}
        line = self.getpos()[0]
        if tag == "head":
            self.in_head = True
        for key in ("src", "href"):
            host = urlparse(a.get(key, "")).netloc
            if host and host not in ("localhost", "127.0.0.1"):
                self.origins.add(host)
        if tag == "img":
            self.images += 1
            if not (a.get("width") and a.get("height")):
                self.problems.append(f"{line}: img-dimensions add width and height to reserve layout space")
            if a.get("fetchpriority") == "high":
                self.prioritized += 1
                if a.get("loading") == "lazy":
                    self.problems.append(f"{line}: img-lcp do not lazy-load the fetchpriority=high image")
            elif a.get("loading") == "lazy":
                self.prioritized += 1
            else:
                self.problems.append(f'{line}: img-lazy add loading="lazy" or mark the LCP image fetchpriority="high"')
        elif tag == "script" and self.in_head and a.get("src"):
            if not ({"defer", "async"} & a.keys()) and a.get("type") != "module":
                self.problems.append(f'{line}: blocking-script add defer, async or type="module" to the head script {a["src"]}')
        elif tag == "iframe" and a.get("loading") != "lazy":
            self.problems.append(f'{line}: iframe-lazy add loading="lazy" to the iframe')
        elif tag == "link":
            rel = a.get("rel", "").lower()
            if rel == "preload" and a.get("as") == "font" and "crossorigin" not in a:
                self.problems.append(f"{line}: font-preload-cors add crossorigin to the font preload")
            if rel == "preload" and a.get("as") == "image" and not a.get("fetchpriority"):
                self.problems.append(f'{line}: preload-image add fetchpriority="high" to the LCP image preload')

    def handle_endtag(self, tag: str) -> None:
        if tag == "head":
            self.in_head = False


if __name__ == "__main__":
    page = WeightAudit()
    page.feed(Path(sys.argv[1]).read_text(encoding="utf-8"))
    page.close()
    print("\n".join(page.problems) if page.problems else "Static weight audit OK")
    print(f"images: {page.images}, lazy or LCP-prioritized: {page.prioritized}, third-party origins: {len(page.origins)}")
    raise SystemExit(1 if page.problems else 0)
```

A page that passes the static audit: save as `index.html` and `app.js` next to it. The hero image is prioritized, the second image is lazy, the iframe is lazy, and the only head script is deferred.

```html
<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Field notes: web performance specimen</title>
<link rel="preload" as="image" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='640' height='360'%3E%3Crect width='640' height='360' fill='%231b4fd8'/%3E%3C/svg%3E" fetchpriority="high">
<script src="app.js" defer></script>
<style>
  *, *::before, *::after { box-sizing: border-box; }
  body { margin: 0; font: 1rem/1.55 system-ui, sans-serif; color: #16202c; background: #f5f7fa; }
  main { max-inline-size: 42rem; margin-inline: auto; padding: 1rem; }
  h1 { font-size: 1.6rem; line-height: 1.2; }
  img { max-inline-size: 100%; height: auto; border-radius: .5rem; display: block; }
  iframe { inline-size: 100%; block-size: 4rem; border: 1px solid #77839a; border-radius: .5rem; background: #fff; }
  #status { min-block-size: 1.5rem; color: #3d4a5c; }
</style>
</head>
<body>
<main>
  <h1>Tide gauge field notes</h1>
  <img src="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='640' height='360'%3E%3Crect width='640' height='360' fill='%231b4fd8'/%3E%3C/svg%3E" alt="Tide gauge station at the north pier" width="640" height="360" fetchpriority="high" decoding="async">
  <p>The station logs water level every ten minutes. The first chart below is the only image on the first screen, so it is marked as the likely LCP element instead of being lazy-loaded.</p>
  <img src="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='640' height='320'%3E%3Crect width='640' height='320' fill='%23116944'/%3E%3C/svg%3E" alt="Hourly water level chart" width="640" height="320" loading="lazy" decoding="async">
  <p>Below-the-fold media waits for the browser to reach it and already carries its final dimensions, so late loading does not shift the layout.</p>
  <iframe loading="lazy" title="Embedded field note" srcdoc="<p>Embedded note: the gauge was serviced on 21 December.</p>"></iframe>
  <p id="status" role="status"></p>
</main>
</body>
</html>
```

`app.js`: the deferred script proves that head scripts run after parsing without blocking the first paint.

```js
const status = document.querySelector("#status");
if (status) status.textContent = "Deferred script loaded after the page was parsed.";
```

What the static audit cannot see — verify these before calling the page fast:

```text
1. Field data: p75 LCP, INP and CLS for the route, split by mobile and desktop, from CrUX or your RUM.
2. LCP: the hero is in the HTML, sized to its slot, served in a modern format; preload only what is not discoverable.
3. INP: long tasks on click or keydown; yield with scheduler.yield() or setTimeout and update the UI before heavy work.
4. CLS: images, video, ads and embeds reserve space; nothing is inserted above content the user is reading.
5. Fonts: system fonts first; self-hosted subsets with font-display and a metric-matched fallback.
6. Third parties: every external origin costs DNS, TLS and main-thread time; remove, defer or proxy what does not earn its place.
```

## Step-by-Step
1. Record the route, its template, device classes and current p75 LCP, INP and CLS from field data.
2. Run the static audit on the server-rendered HTML; fix every finding before touching bundlers or caches.
3. Find the LCP element in DevTools (Performance panel or the LCP badge); make sure it is in the HTML, not lazy-loaded and served at the right size and format.
4. Profile interactions with a 4× CPU slowdown; shorten handlers, yield long work, defer non-urgent scripts and move analytics after load.
5. Watch a reload with layout shift highlighting; reserve space for every late element and fix fonts with `font-display` and fallback metrics.
6. List every third-party origin with its bytes and main-thread time; delete, defer or proxy the ones that do not justify their cost.
7. Re-measure field data after release; keep the budgets in CI or a dashboard and treat regressions as bugs.

## Validation
- The static audit exits 0 on the specimen with `Static weight audit OK` and exits 1, naming the line, for a head script without `defer`/`async`, an image without dimensions, an image that is neither lazy nor LCP-prioritized, an LCP image marked lazy, an iframe without `loading="lazy"`, a font preload without `crossorigin` or an image preload without `fetchpriority`.
- The specimen loads in a browser with the deferred script setting the status text, the hero image visible immediately and the second image and iframe loading lazily.
- The route's field numbers are written next to the budgets and compared after release; lab numbers are reported only as causes, never as proof of passing.
- A passing static audit is not a performance guarantee: it checks markup patterns only and does not measure network, server or main-thread time.

## Troubleshooting
- LCP is slow although the hero is small: check that it is in the initial HTML and not discovered late through CSS or JavaScript, and that it is not lazy-loaded.
- INP is high only on one control: profile that handler; split the work, yield before the expensive part and update visual feedback first.
- CLS appears on slow connections: late banners, cookie bars and ads are inserted above content; reserve their space or render them in a fixed overlay.
- The audit flags an image that is intentionally eager: mark the LCP image `fetchpriority="high"` instead of adding lazy loading.
- Third-party count is high with zero findings: the audit reports origins but cannot judge value; remove or defer tags one by one and re-measure.

## Primary Sources
- [web.dev: Core Web Vitals](https://web.dev/articles/vitals) · [LCP](https://web.dev/articles/lcp) · [INP](https://web.dev/articles/inp) · [CLS](https://web.dev/articles/cls)
- [web.dev: Optimize LCP](https://web.dev/articles/optimize-lcp) · [Optimize INP](https://web.dev/articles/optimize-inp) · [Optimize CLS](https://web.dev/articles/optimize-cls)
- [Chrome UX Report](https://developer.chrome.com/docs/crux) · [MDN: Lazy loading](https://developer.mozilla.org/en-US/docs/Web/Performance/Lazy_loading) · [MDN: fetchpriority](https://developer.mozilla.org/en-US/docs/Web/HTML/Reference/Attributes/fetchpriority)
- [MDN: rel=preload](https://developer.mozilla.org/en-US/docs/Web/HTML/Reference/Attributes/rel/preload) · [MDN: content-visibility](https://developer.mozilla.org/en-US/docs/Web/CSS/content-visibility) · [MDN: Scheduler.yield()](https://developer.mozilla.org/en-US/docs/Web/API/Scheduler/yield)
