---
name: ui-states-audit
description: "Audit a data-bearing UI region for missing loading, empty, error, offline and long-content states, and ship a state matrix with a runnable specimen."
category: design
tags: [ui-states, design, ux, loading, empty-state, error-handling, accessibility, frontend]
models: [sonnet, opus, gpt-6, gemini-3, glm-5]
version: 1.0.0
created: 2026-12-21
updated: 2026-12-21
author: ssrjkk
---

# UI States Audit

> Agents build the happy path and call it done. The missing states are where users actually live.

## Quick Start
1. Pick one data-bearing region (a list, a card, a panel) and list every state it can be in before writing any markup.
2. Mark each state with where the user sees or hears it: heading, inline text, button, live region. Blank means missing.
3. Save the filled matrix as `states.txt` and run the checker from Examples; fix every `missing:` line, then build the specimen.

## When to Use
- When a screen only shows the success state and everyone assumes loading, empty and error "will be handled later".
- When a review finds "Something went wrong", an endless spinner, or "No data" shown for a failed request.
- When adding a list, dashboard, search results, inbox or any region that fetches data asynchronously.
- Not for static marketing pages without data (`design/landing-page-pro`) or for visual polish unrelated to state logic (`design/ui-polish-audit`).

## Best Practices
- **Separate loading from refreshing.** First load may show a skeleton with `aria-busy="true"`; a refresh keeps the old content in place and announces progress instead of blanking the screen.
- **Split empty into three states.** First use (what this is and the primary action), cleared (confirm the deletion and offer Undo), and no results (repeat the active query and offer Clear filters). An error is never an empty state.
- **Put errors inside the failing region.** Say what failed and what to do next, keep whatever the user typed or selected, and offer Retry. Add a timeout so a pending request always ends in a retryable error instead of an endless spinner.
- **Show partial and stale data honestly.** Tell the user what is missing ("Showing 20 of 214"), when data was last updated, and whether actions are disabled while offline. Do not silently present cached data as fresh.
- **Plan for long content.** Pagination or "Show more" with the total count, a stable row height, and an explicit end marker. Do not let a thousand rows push the footer out of reach.
- **Confirm success where the action happened.** A short `role="status"` message near the control, not only a toast in the corner.
- **Keep layout stable.** Reserve the region's minimum height so the page does not jump between skeleton, empty and error; keep controls at least 44 px high and reachable by keyboard.
- **Announce sparingly.** Use `role="status"` for polite updates and `role="alert"` only for errors that need immediate attention; set `aria-busy` on the region while it loads, and never move focus on a background refresh.

## Dependencies
A current browser for the specimen. The checker needs Python 3.10+ and no packages.

## Examples

The matrix for a saved-searches panel, saved as `states.txt` (one line per state):

```text
loading = skeleton rows, aria-busy on the panel, status "Loading saved searches"
refreshing = previous rows stay visible, status "Refreshing", controls remain usable
empty_first_use = "No saved searches yet" + Save current search
empty_cleared = "Saved search deleted" + Undo
no_results = active query in the heading + Clear filters
error = inline alert with reason + Retry, filters kept
offline = banner "You are offline" + cached data marked as local
partial = "Showing 20 of 214" + what is missing + Retry
success = status "Saved Invoices Q3" next to the save button
long_content = page size 20 + "Show 20 more (214 total)" + end marker
```

The state gate: exit code 1 lists every state that has no visible or announced answer.

```python
from pathlib import Path
import sys

REQUIRED = (
    "loading", "refreshing", "empty_first_use", "empty_cleared", "no_results",
    "error", "offline", "partial", "success", "long_content",
)


def parse_matrix(text: str) -> dict[str, str]:
    covered: dict[str, str] = {}
    for line in text.splitlines():
        if "=" in line and not line.lstrip().startswith("#"):
            key, value = line.split("=", 1)
            covered[key.strip()] = value.strip()
    return covered


def missing_states(covered: dict[str, str]) -> list[str]:
    return [state for state in REQUIRED if not covered.get(state, "").strip()]


if __name__ == "__main__":
    covered = parse_matrix(Path(sys.argv[1]).read_text(encoding="utf-8"))
    missing = missing_states(covered)
    print("\n".join(f"missing: {state}" for state in missing) if missing else "All states covered")
    raise SystemExit(1 if missing else 0)
```

Questions to ask about every state in the matrix:

```text
1. What happened?            (plain words, no raw error codes)
2. What can I do now?        (one primary action: retry, clear filters, save, undo)
3. What happens next?        (loading ends in data or a retryable error, never in a spinner forever)
Never: "No data" for a failure, a toast as the only error, a disabled whole page while one region loads.
```

A runnable specimen: save as `index.html` and switch states with the radio group to check messages, announcements and layout stability at 320 px and desktop width.

```html
<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Saved searches: state specimen</title>
<style>
  *, *::before, *::after { box-sizing: border-box; }
  body { margin: 0; font: 1rem/1.5 system-ui, sans-serif; color: #16202c; background: #f5f7fa; }
  main { max-inline-size: 42rem; margin-inline: auto; padding: 1rem; }
  [hidden] { display: none !important; }
  fieldset { border: 1px solid #77839a; border-radius: .5rem; padding: .75rem; margin: 0 0 1rem; }
  legend { font-weight: 600; padding-inline: .25rem; }
  .switcher { display: flex; flex-wrap: wrap; gap: .25rem 1rem; }
  .switcher label { display: inline-flex; align-items: center; gap: .35rem; min-block-size: 44px; cursor: pointer; }
  #panel { min-block-size: 21rem; background: #fff; border: 1px solid #77839a; border-radius: .75rem; padding: 1rem; }
  h1 { font-size: 1.6rem; line-height: 1.2; }
  h2 { font-size: 1.15rem; line-height: 1.3; margin-block: 0 0.5rem; }
  button, a { font: inherit; }
  button { min-block-size: 44px; padding: .4rem 1rem; border-radius: .5rem; border: 1px solid #1b4fd8; background: #1b4fd8; color: #fff; cursor: pointer; }
  button.secondary { background: #fff; color: #1b4fd8; }
  button:focus-visible, a:focus-visible, input:focus-visible { outline: 3px solid #1b4fd8; outline-offset: 2px; }
  #status { min-block-size: 1.5rem; margin: 0 0 .5rem; color: #3d4a5c; }
  .skeleton { block-size: 1rem; border-radius: .25rem; background: #d9e0ea; margin-block: .6rem; }
  .alert { border-inline-start: .35rem solid #b42318; background: #fdf1ef; padding: .75rem; border-radius: .25rem; }
  .banner { background: #fff4d6; border: 1px solid #8a4b00; padding: .5rem .75rem; border-radius: .25rem; }
  ol { margin-block: .5rem; padding-inline-start: 1.25rem; }
  li { padding-block: .2rem; }
</style>
</head>
<body>
<main>
  <h1>Saved searches</h1>
  <fieldset class="switcher">
    <legend>Preview a state</legend>
    <label><input type="radio" name="state" value="loading" checked> Loading</label>
    <label><input type="radio" name="state" value="refreshing"> Refreshing</label>
    <label><input type="radio" name="state" value="empty_first_use"> First use</label>
    <label><input type="radio" name="state" value="empty_cleared"> Cleared</label>
    <label><input type="radio" name="state" value="no_results"> No results</label>
    <label><input type="radio" name="state" value="error"> Error</label>
    <label><input type="radio" name="state" value="offline"> Offline</label>
    <label><input type="radio" name="state" value="partial"> Partial</label>
    <label><input type="radio" name="state" value="success"> Saved</label>
    <label><input type="radio" name="state" value="long_content"> Long list</label>
  </fieldset>

  <section id="panel" aria-labelledby="panel-title" aria-busy="true">
    <h2 id="panel-title">Saved searches</h2>
    <p id="status" role="status"></p>

    <div data-state="loading">
      <div class="skeleton" aria-hidden="true"></div>
      <div class="skeleton" aria-hidden="true" style="inline-size: 80%"></div>
      <div class="skeleton" aria-hidden="true" style="inline-size: 60%"></div>
    </div>
    <div data-state="refreshing" hidden>
      <p>Showing the last loaded results while the list refreshes.</p>
      <ol><li>Invoices Q3 · overdue</li><li>Renewals · next 30 days</li></ol>
    </div>
    <div data-state="empty_first_use" hidden>
      <h3>No saved searches yet</h3>
      <p>Save a search to reuse its filters the next time you open this page.</p>
      <button type="button">Save current search</button>
    </div>
    <div data-state="empty_cleared" hidden>
      <p>Saved search "Renewals" deleted.</p>
      <button type="button" class="secondary">Undo</button>
    </div>
    <div data-state="no_results" hidden>
      <h3>No saved searches match "invoices Q3"</h3>
      <p>The search covers names only. The query and the folder filter are still active.</p>
      <button type="button" class="secondary">Clear filters</button>
    </div>
    <div data-state="error" hidden>
      <p class="alert" role="alert">We could not load saved searches. Your filters were not changed.</p>
      <button type="button">Retry</button>
    </div>
    <div data-state="offline" hidden>
      <p class="banner">You are offline. Showing searches saved on this device; deleting is unavailable.</p>
      <ol><li>Invoices Q3 · overdue</li><li>Renewals · next 30 days</li></ol>
    </div>
    <div data-state="partial" hidden>
      <p>Showing 20 of 214 saved searches. Two shared folders could not be read.</p>
      <ol><li>Invoices Q3 · overdue</li><li>Renewals · next 30 days</li></ol>
      <button type="button" class="secondary">Retry the missing folders</button>
    </div>
    <div data-state="success" hidden>
      <p>"Invoices Q3" was saved to your account.</p>
      <ol><li>Invoices Q3 · overdue</li><li>Renewals · next 30 days</li></ol>
    </div>
    <div data-state="long_content" hidden>
      <p>Showing 20 of 214 saved searches.</p>
      <ol><li>Invoices Q3 · overdue</li><li>Renewals · next 30 days</li><li>Unpaid estimates · this month</li></ol>
      <button type="button" class="secondary">Show 20 more (214 total)</button>
    </div>
  </section>
</main>
<script>
  const panel = document.querySelector("#panel");
  const status = document.querySelector("#status");
  const labels = {
    loading: "Loading saved searches.",
    refreshing: "Refreshing saved searches. Previous results stay visible.",
    empty_first_use: "No saved searches yet. Save current search.",
    empty_cleared: "Saved search deleted. Undo is available.",
    no_results: "No saved searches match the current query. Clear filters is available.",
    error: "Saved searches could not be loaded. Retry is available.",
    offline: "You are offline. Local saved searches are shown.",
    partial: "Showing 20 of 214 saved searches. Two folders are unavailable.",
    success: "Saved Invoices Q3.",
    long_content: "Showing 20 of 214 saved searches. Show 20 more.",
  };
  const sections = [...panel.querySelectorAll("[data-state]")];

  function show(state) {
    panel.setAttribute("aria-busy", String(state === "loading" || state === "refreshing"));
    for (const section of sections) section.hidden = section.dataset.state !== state;
    status.textContent = labels[state];
  }

  for (const input of document.querySelectorAll('input[name="state"]')) {
    input.addEventListener("change", () => show(input.value));
  }
  show(document.querySelector('input[name="state"]:checked').value);
</script>
</body>
</html>
```

## Step-by-Step
1. Name the region and every async source that feeds it; write the state list before touching the UI.
2. Fill `states.txt` for the region: what the user sees, which action is offered and what is announced for each state.
3. Run the state gate and fix every missing or empty line; split "empty" into first use, cleared and no results where they differ.
4. Build the specimen from the matrix, keep one state model (a `data-state` switch or equivalent) instead of scattered booleans.
5. Check the region at 320 px and desktop width; confirm `aria-busy` during loading and that success and error text is announced.
6. Test the ugly paths: slow network, timeout then Retry, refresh while data is visible, offline delete, 200+ rows.
7. Record the matrix next to the component or in the design spec (`design/design-spec-md`) so the states survive the next refactor.

## Validation
- The state gate exits 0 on the filled matrix and exits 1 with `missing:` lines when any required state has no visible or announced answer.
- The specimen switches all ten states without layout jumps; the panel reserves its minimum height and controls stay at least 44 px high.
- Loading and refreshing set `aria-busy`; error uses `role="alert"` inside the region; polite updates use `role="status"`.
- Error, offline and partial states keep existing content or input and offer one clear next action; no state shows an endless spinner.
- This is a specimen and static audit, not a screen-reader test or a claim of WCAG conformance.

## Troubleshooting
- The empty state says "No data" after a failed request: split the condition into error, offline and empty; check the request result before rendering the list.
- The screen jumps between states: reserve `min-block-size` on the region and keep skeleton rows at the final row height.
- A refresh blanks the list: keep previous data rendered while `aria-busy` is true and swap content only on success.
- Screen-reader users hear nothing on success: put the message in a persistent `role="status"` element that already exists in the DOM; toggling `hidden` on the container can suppress the announcement.
- A spinner never ends: add a timeout and a retry path; a pending state must always have an exit.

## Primary Sources
- [W3C/WAI: Status Messages (SC 4.1.3)](https://www.w3.org/WAI/WCAG22/Understanding/status-messages.html)
- [W3C/WAI: Error Identification (SC 3.3.1)](https://www.w3.org/WAI/WCAG22/Understanding/error-identification.html)
- [W3C/WAI: Error Suggestion (SC 3.3.3)](https://www.w3.org/WAI/WCAG22/Understanding/error-suggestion.html)
- [W3C/WAI: Target Size (Minimum) (SC 2.5.8)](https://www.w3.org/WAI/WCAG22/Understanding/target-size-minimum.html)
- [MDN: aria-busy](https://developer.mozilla.org/en-US/docs/Web/Accessibility/ARIA/Reference/Attributes/aria-busy) · [MDN: aria-live](https://developer.mozilla.org/en-US/docs/Web/Accessibility/ARIA/Reference/Attributes/aria-live)
