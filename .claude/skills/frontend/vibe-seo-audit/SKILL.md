---
name: vibe-seo-audit
description: "Audits initial HTML, indexability signals, Open Graph and local performance workflows without promising search indexing or ranking."
category: frontend
tags: [seo, ssr, nextjs, astro, pagespeed, open-graph, mcp, frontend]
models: [sonnet, opus, gpt-6, gemini-3, glm-5]
version: 1.0.0
created: 2026-10-28
updated: 2026-10-28
author: ssrjkk
---
# Website SEO, Rendering & Performance Audit

## When to Use

Use when an approved site has sparse initial HTML, weak metadata or unexpected share previews. A client-rendered page is not automatically unindexable; compare the raw response and what renders, then decide whether static generation or SSR is justified.

## Quick Start

Save the example as `audit.py`. It reads a local HTML file without making network requests. Create this synthetic fixture in the same directory.

```bash
cat > page.html <<'HTML'
<!doctype html>
<html lang="en">
<head>
  <title>Workshop guide</title>
  <meta content="Lessons for a local workshop" name="description">
  <meta content="https://example.com/share.png" property="og:image">
</head>
<body><main><h1>Workshop guide</h1><p>Learn the workshop workflow.</p></main></body>
</html>
HTML
```

## Examples

<!-- catalog-quality-smoke -->
```python
import sys
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit


class Page(HTMLParser):
    def __init__(self):
        super().__init__()
        self.title = []
        self.main = []
        self.description = []
        self.images = []
        self.in_title = self.in_main = False
        self.ignored = []

    def handle_starttag(self, tag, attrs):
        if tag in {"template", "script", "style"}:
            self.ignored.append(tag)
            return
        if self.ignored:
            return
        fields = dict(attrs)
        self.in_title |= tag == "title"
        self.in_main |= tag == "main"
        if tag == "meta":
            content = (fields.get("content") or "").strip()
            if (fields.get("name") or "").lower() == "description":
                self.description.append(content)
            if fields.get("property") == "og:image":
                self.images.append(content)

    def handle_endtag(self, tag):
        if self.ignored:
            if tag == self.ignored[-1]:
                self.ignored.pop()
            return
        if tag == "title":
            self.in_title = False
        if tag == "main":
            self.in_main = False

    def handle_data(self, data):
        if self.ignored:
            return
        if self.in_title and data.strip():
            self.title.append(data)
        if self.in_main and data.strip():
            self.main.append(data)


def audit(html: str) -> list[str]:
    page = Page()
    page.feed(html)
    page.close()
    checks = [
        (bool(page.title), "missing title text"),
        (bool(page.main), "missing main text in initial HTML"),
        (len(page.description) == 1 and bool(page.description[0]), "expected one nonempty description"),
    ]
    try:
        image = urlsplit(page.images[0]) if page.images else urlsplit("")
        has_image = image.scheme == "https" and bool(image.hostname)
    except ValueError:
        has_image = False
    checks.append((has_image, "first og:image must be an absolute HTTPS URL"))
    return [message for passed, message in checks if not passed]


if __name__ == "__main__":
    issues = audit(Path(sys.argv[1]).read_text(encoding="utf-8"))
    print("\n".join(issues) if issues else "OK")
    raise SystemExit(bool(issues))
```

```bash
python audit.py page.html
```

## Step-by-Step

1. Compare route HTML at the source with the rendered page. For an approved deployment, record final status, redirects, `X-Robots-Tag`, and canonical URL; test actual routes, not only the landing page.
2. Keep canonical and sitemap URLs consistent; choose a deliberate indexability policy. Do not use robots.txt as a privacy control or as a replacement for noindex.
3. Validate actual social previews separately: publish an accessible image and provide Open Graph title, type, image, URL and image alternative text. Platforms can cache or choose different previews.
4. Compare lab traces under matched settings; use available field data at the 75th percentile before asserting LCP is good (≤ 2.5 s).

## Validation

The local page prints `OK`. Strip text from `<main>` or make `og:image` relative and the checker exits 1. Run the report on a saved response for each route if available; verify canonical, indexability, sitemap, share rendering and performance by separate checks.

## Limits and Troubleshooting

The sample is a content heuristic for well-formed HTML, not a browser, conformance validator, CMS or ranking tool. A <main> full of placeholder text can pass; an intentionally image-only page can fail. No ranking, indexing, preview, Lighthouse score or LCP is guaranteed. Do not blindly preload every image or target a fixed hero file size.

## References

- [Google JavaScript SEO](https://developers.google.com/search/docs/crawling-indexing/javascript/javascript-seo-basics)
- [Google robots.txt guidance](https://developers.google.com/search/docs/crawling-indexing/robots/intro)
- [Open Graph protocol](https://ogp.me/)
- [LCP guidance](https://web.dev/articles/lcp)
