---
name: browser-automation
description: "Verify browser UI with Playwright: accessible locators, explicit assertions, controlled network fixtures, and CI."
category: qa
tags: [playwright, browser, e2e, testing, automation, fixtures, selectors]
models: [sonnet, opus, gpt-6, gemini-3, glm-5]
version: 1.1.0
created: 2026-09-25
updated: 2026-12-12
author: ssrjkk
---
# Browser Automation

Use Playwright to verify what a user sees and does. Use a controlled API response to diagnose UI behavior; keep a separate integration test for the real service.

## Quick Start

Create a virtual environment, then install Python Playwright and Chromium. On a fresh Linux CI runner use `python -m playwright install --with-deps chromium` to install the browser and system libraries.

```bash
python -m pip install playwright
python -m playwright install chromium
python browser_contract.py
```

Save the next block as `browser_contract.py`. It runs three independent browser contexts against an in-memory sample page. No website, running server, or credentials are required.

## Examples

```python
import os
from urllib.parse import parse_qs, urlsplit

from playwright.sync_api import expect, sync_playwright

ORIGIN = "https://fixture.test"
PAGE = """<!doctype html>
<html lang="en"><meta charset="utf-8"><title>Catalog fixture</title>
<form>
  <label>Search <input name="q" required></label>
  <button>Find</button>
</form>
<p role="status"></p>
<ul aria-label="Results"></ul>
<script>
const form = document.querySelector("form");
const status = document.querySelector("[role=status]");
const list = document.querySelector("ul");
form.addEventListener("submit", async (event) => {
  event.preventDefault();
  list.replaceChildren();
  status.textContent = "Searching";
  try {
    const r = await fetch("/api/search?" + new URLSearchParams(new FormData(form)));
    if (!r.ok) throw new Error("Search failed");
    const {items} = await r.json();
    for (const name of items) {
      const li = document.createElement("li");
      li.textContent = name;
      list.append(li);
    }
    status.textContent = items.length ? "Results found" : "No matches";
  } catch {
    status.textContent = "Search unavailable";
  }
});
</script></html>
"""


def check(browser, http_status, items, expected_label):
    with browser.new_context(service_workers="block") as context:
        context.set_default_timeout(3_000)
        page = context.new_page()
        calls = []
        unexpected = []
        errors = []
        page.on("pageerror", lambda error: errors.append(str(error)))

        def intercept(route):
            url = urlsplit(route.request.url)
            if url.scheme == "https" and url.netloc == "fixture.test":
                if url.path == "/":
                    route.fulfill(content_type="text/html; charset=utf-8", body=PAGE)
                    return
                if url.path == "/api/search":
                    calls.append((route.request.method, parse_qs(url.query)))
                    route.fulfill(status=http_status, json={"items": items})
                    return
            unexpected.append(route.request.url)
            route.abort()

        context.route("**/*", intercept)
        page.goto(ORIGIN, wait_until="domcontentloaded")
        page.get_by_role("textbox", name="Search").fill("pytest basics")
        page.get_by_role("button", name="Find").click()
        expect(page.get_by_role("status")).to_have_text(expected_label, timeout=3_000)
        expect(page.get_by_role("listitem")).to_have_count(len(items), timeout=3_000)
        if items:
            expect(page.get_by_role("listitem")).to_have_text(items, timeout=3_000)
        assert calls == [("GET", {"q": ["pytest basics"]})], calls
        assert not errors, errors
        assert not unexpected, unexpected


with sync_playwright() as playwright:
    browser = playwright.chromium.launch(
        executable_path=os.environ.get("PLAYWRIGHT_CHROMIUM_EXECUTABLE") or None
    )
    try:
        check(browser, 200, ["pytest"], "Results found")
        check(browser, 200, [], "No matches")
        check(browser, 503, [], "Search unavailable")
    finally:
        browser.close()
print("browser contract: 3 cases passed")
```

The expected output is `browser contract: 3 cases passed`. A browser error, a missed request, a wrong query, or an incorrect UI result fails the command. The failure case expects a visible error, not a successful empty state.

## When to Use

- A loading, empty, offline or server-error state must look and behave differently.
- A form must send the value the user entered, not simply navigate to the next screen.
- Use a backend contract test instead when the risk is response compatibility rather than the UI.

## Step-by-Step

1. Identify the visible outcome and the expected request before opening the browser.
2. Register route handlers in a fresh context, before navigation. Unexpected requests fail the test.
3. Submit real input through the form and check both the visible status and the matching result rows.
4. Repeat with an empty success and a server error to rule out a shared fallback.

## Validation

Run the exercise after changing its error message to `No matches`. The two successful scenarios remain valid, but the last check must reject the mislabeled failure. Restore the original and rerun. If setup fails before navigation, check the browser installation first; that is not a failed UI contract.

## Best Practices

- Select controls by accessible role and label. For lists, assert the item contents as well as the state shown to the user.
- Wait for UI assertions, not fixed sleeps or `networkidle`. Use a specific response wait only when that response is part of the contract.
- Register routes before navigation. Block service workers in this isolated fixture so they cannot bypass interception. Never silently fall through to public requests in a fixture test.
- Fix isolation, test data and readiness before enabling retries. A test passing on retry is a flaky signal, not a fix.
- This fixture does not verify the deployed backend, auth, CORS, service workers, or performance. Add targeted tests against a test environment you control for those concerns.

## References

- [Playwright: Mock APIs](https://playwright.dev/python/docs/mock)
- [Playwright: Assertions](https://playwright.dev/python/docs/test-assertions)
- [Playwright: Network](https://playwright.dev/python/docs/network)
