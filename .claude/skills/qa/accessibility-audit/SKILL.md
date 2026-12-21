---
name: accessibility-audit
description: "Audit a page against WCAG 2.2 AA with static checks, a manual keyboard and zoom pass, and a findings table that separates verified barriers from guesses."
category: qa
tags: [accessibility, wcag, audit, qa, html, keyboard, focus, contrast]
models: [sonnet, opus, gpt-6, gemini-3, glm-5]
version: 1.0.0
created: 2026-12-21
updated: 2026-12-21
author: ssrjkk
---

# Accessibility Audit

> Automated checks catch a minority of real barriers. The audit is static checks plus a keyboard, a zoom and a screen-reader pass — with evidence for every finding.

## Quick Start
1. Run the static linter from Examples on the page HTML; fix language, title, landmarks, headings, labels and accessible names first.
2. Do the manual pass from the checklist on every page and state: keyboard only, 200 % zoom, 320 px reflow, screen reader, contrast of real pairs.
3. Record every barrier in the findings table with criterion, location, evidence and severity — and state plainly what was not checked.

## When to Use
- Before release of any page, form or component that people must operate with a keyboard, a screen reader or enlarged text.
- When an automated report says "0 violations" and nobody has yet pressed Tab through the page.
- When adding dialogs, menus, custom controls, carousels, drag interactions or authentication flows (WCAG 2.2 additions).
- For design-level contrast and token pairs see `design/dark-mode-tokens` and `design/ui-ux-system-pro`; for end-to-end browser checks see `qa/browser-automation`.

## Best Practices
- **Start with native semantics.** Use `<button>` for actions, `<a href>` for navigation, real `<table>` for tables and `<label for>` for fields. ARIA only fills gaps: a `div` with `role="button"` must also be focusable, operable by Enter and Space and named.
- **One page, one outline.** `<html lang>`, a unique descriptive `<title>`, one `<h1>`, headings in order without skipped levels, landmarks (`header`, `nav`, `main`, `footer`), and a skip link to `#main` as the first focusable element.
- **Every control and image has a name.** Meaningful images get `alt` text; decorative images and icons get `alt=""` or `aria-hidden="true"`. Icon-only buttons take `aria-label`. Link text makes sense out of context: no "click here", no bare "read more".
- **Keyboard is the baseline.** Everything works with Tab, Shift+Tab, Enter, Space, arrows and Escape in a logical order; no positive `tabindex`; no keyboard trap; focus moves into dialogs and returns to the trigger; focus is always visible (≥ 3:1 against its background) and never hidden under sticky headers.
- **Forms explain and forgive.** Persistent labels, hints via `aria-describedby`, `aria-invalid` with a message that says how to fix it, an error summary that receives focus, `autocomplete` tokens so the page does not ask twice (3.3.7), and no cognitive puzzle to sign in (3.3.8).
- **Contrast on real pairs.** 4.5:1 for body text, 3:1 for large text (24 px, or 18.66 px bold), icons, input borders, chart lines and focus rings, in every state and both themes. Check the computed colors, not the palette.
- **Target size and pointer.** Interactive targets at least 24 × 24 CSS px (2.5.8 AA) or spaced so that a 24 px circle does not overlap another; 44 px is a good comfort goal. Every drag action has a single-pointer alternative (2.5.7).
- **Time, motion and status.** Auto-playing motion over 5 s can be paused; nothing flashes three times per second; `prefers-reduced-motion` is respected; status messages and errors are announced with `role="status"` or `role="alert"`.
- **Reflow and zoom.** 200 % zoom and a 320 CSS px viewport work without two-dimensional scrolling (tables and maps excepted); text spacing overrides from 1.4.12 do not clip content.
- **Report honestly.** Automated tools find only a subset of issues; a clean linter is not conformance. Mark each finding as verified (with steps or selector) or needs manual check, and never write "fully accessible" or "WCAG compliant" without a complete audit by people.

## Dependencies
A current browser for manual passes (keyboard, zoom, a screen reader or OS reader such as NVDA, VoiceOver or Orca). The static linter needs Python 3.10+ and no packages.

## Examples

The manual pass and the findings table to fill after the static linter:

```text
Static checks catch only part of WCAG; run these by hand on every page and state:
1. Keyboard only: Tab through the page, activate every control, confirm visible focus and a way out of dialogs.
2. Zoom and reflow: 200 % zoom and 320 px width without horizontal scrolling; text spacing overrides (1.4.12).
3. Screen reader smoke: landmarks, headings, form labels and errors, live announcements.
4. Contrast of real pairs: text 4.5:1; large text, UI borders, icons and focus rings 3:1.
5. Motion and time: reduced motion, pause for auto-playing content, nothing flashes 3+ times per second.
Findings: criterion | page and state | selector or steps | evidence | severity | verified or needs manual check
```

The static linter: exit code 1 lists every failed check with its line number; a clean result still requires the manual pass.

```python
from html.parser import HTMLParser
from pathlib import Path
import sys


class PageAudit(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.problems: list[str] = []
        self._interactive: list[dict] = []
        self._labelled: set[str] = set()
        self._implicit_label = 0
        self.headings: list[tuple[int, int]] = []
        self.title = False
        self.has_lang = False
        self.has_skip = False

    def _flag(self, line: int, code: str, message: str) -> None:
        self.problems.append(f"{line}: {code} {message}")

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        a = {name: (value or "") for name, value in attrs}
        line = self.getpos()[0]
        if tag == "html":
            self.has_lang = bool(a.get("lang", "").strip())
        elif tag == "title":
            self.title = True
        elif tag == "label":
            if a.get("for"):
                self._labelled.add(a["for"])
            else:
                self._implicit_label += 1
        elif tag == "img":
            if "alt" not in a:
                self._flag(line, "img-alt", "img needs alt (empty alt for decorative images)")
            elif a["alt"].strip() and self._interactive:
                self._interactive[-1]["named"] = True
        elif tag == "a" and a.get("href") == "#main":
            self.has_skip = True
        elif tag == "input":
            kind = a.get("type", "text").lower()
            if kind not in ("hidden", "submit", "button", "reset", "image"):
                named = (a.get("aria-label", "").strip() or a.get("aria-labelledby", "").strip()
                         or (a.get("id") and a["id"] in self._labelled) or self._implicit_label > 0)
                if not named:
                    self._flag(line, "input-label", f"input {a.get('id') or a.get('name') or '?'} has no label")
        elif tag in ("a", "button") and (tag == "button" or "href" in a):
            named = bool(a.get("aria-label", "").strip() or a.get("aria-labelledby", "").strip())
            self._interactive.append({"tag": tag, "line": line, "named": named, "text": []})
        if len(tag) == 2 and tag[0] == "h" and "1" <= tag[1] <= "6":
            self.headings.append((int(tag[1]), line))
        if "tabindex" in a and a["tabindex"].lstrip("+").isdigit() and int(a["tabindex"]) > 0:
            self._flag(line, "tabindex", "positive tabindex breaks the natural focus order")

    def handle_data(self, data: str) -> None:
        if self._interactive:
            self._interactive[-1]["text"].append(data)

    def handle_endtag(self, tag: str) -> None:
        if tag == "label" and self._implicit_label:
            self._implicit_label -= 1
        if tag in ("a", "button") and self._interactive and self._interactive[-1]["tag"] == tag:
            item = self._interactive.pop()
            if not item["named"] and not "".join(item["text"]).strip():
                self._flag(item["line"], "name", f"<{tag}> has no accessible name")


def audit(html: str) -> list[str]:
    page = PageAudit()
    page.feed(html)
    page.close()
    problems = list(page.problems)
    if not page.has_lang:
        problems.insert(0, "1: html-lang <html> needs a lang attribute")
    if not page.title:
        problems.insert(0, "1: title <title> is missing")
    levels = [level for level, _line in page.headings]
    if levels.count(1) != 1:
        problems.append(f"1: h1 expected exactly one <h1>, found {levels.count(1)}")
    elif levels and levels[0] != 1:
        problems.append(f"{page.headings[0][1]}: h1 the first heading must be <h1>")
    for (previous, _), (level, line) in zip(page.headings, page.headings[1:]):
        if level > previous + 1:
            problems.append(f"{line}: heading-skip h{previous} to h{level}")
    if not page.has_skip:
        problems.append('1: skip-link add <a href="#main"> as the first focusable element')
    return problems


if __name__ == "__main__":
    source = Path(sys.argv[1]).read_text(encoding="utf-8")
    issues = audit(source)
    print("\n".join(issues) if issues else "Static audit OK; manual keyboard, zoom and screen-reader passes still required")
    raise SystemExit(1 if issues else 0)
```

A passing specimen: save as `index.html`. It has landmarks, a skip link, labelled fields with autofill tokens, a captioned table, a named icon button, decorative images hidden from assistive technology and visible focus styles.

```html
<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Library account: accessibility specimen</title>
<style>
  *, *::before, *::after { box-sizing: border-box; }
  body { margin: 0; font: 1rem/1.55 system-ui, sans-serif; color: #16202c; background: #f5f7fa; }
  a { color: #1742b5; }
  .skip { position: absolute; inset-inline-start: -999px; top: 0; padding: .5rem .75rem; background: #fff; }
  .skip:focus { inset-inline-start: .5rem; top: .5rem; z-index: 10; }
  header, nav, main, footer { max-inline-size: 44rem; margin-inline: auto; padding: .75rem 1rem; }
  nav ul { display: flex; flex-wrap: wrap; gap: .5rem 1.25rem; list-style: none; margin: 0; padding: 0; }
  nav a, footer a { display: inline-flex; align-items: center; min-block-size: 44px; }
  h1 { font-size: 1.6rem; line-height: 1.2; }
  label { display: block; font-weight: 600; margin-block: .75rem .25rem; }
  .hint { margin: 0 0 .25rem; color: #44526a; font-size: .925rem; }
  input[type="email"] { inline-size: 100%; min-block-size: 44px; padding: .5rem .65rem; font: inherit; border: 1px solid #5d6b82; border-radius: .5rem; }
  .check { display: flex; align-items: center; gap: .5rem; font-weight: 400; }
  .check input { inline-size: 1.25rem; block-size: 1.25rem; }
  button { min-block-size: 44px; min-inline-size: 44px; padding: .35rem .8rem; font: inherit; border-radius: .5rem; border: 1px solid #1b4fd8; background: #1b4fd8; color: #fff; cursor: pointer; }
  :focus-visible { outline: 3px solid #1646a0; outline-offset: 2px; }
  table { border-collapse: collapse; inline-size: 100%; }
  caption { text-align: start; font-weight: 600; padding-block: .5rem; }
  th, td { padding: .45rem .6rem; border-block-end: 1px solid #77839a; text-align: start; }
  .muted { color: #44526a; font-size: .925rem; }
</style>
</head>
<body>
<a class="skip" href="#main">Skip to main content</a>
<header>
  <p><strong>North Pier Library</strong></p>
</header>
<nav aria-label="Primary">
  <ul>
    <li><a href="#account">Account</a></li>
    <li><a href="#loans">Current loans</a></li>
  </ul>
</nav>
<main id="main" tabindex="-1">
  <h1>Your library account</h1>
  <p>Signed in as <strong>Ada Lovelace</strong> <img src="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='48' height='24'%3E%3Crect width='48' height='24' rx='4' fill='%231b4fd8'/%3E%3C/svg%3E" alt="Gold member" width="48" height="24"></p>

  <section id="account" aria-labelledby="account-title">
    <h2 id="account-title">Reminder email</h2>
    <form novalidate>
      <label for="email">Reminder email</label>
      <p class="hint" id="email_hint">We send due-date reminders here. We never share it.</p>
      <input id="email" name="email" type="email" autocomplete="email" inputmode="email" aria-describedby="email_hint" value="ada@example.org">
      <label class="check"><input type="checkbox" id="digest" name="digest" checked> Include the monthly new-arrivals digest</label>
      <p><button type="submit">Save reminder settings</button></p>
    </form>
  </section>

  <section id="loans" aria-labelledby="loans-title">
    <h2 id="loans-title">Current loans</h2>
    <table>
      <caption>Loans due in December 2026</caption>
      <thead>
        <tr><th scope="col">Title</th><th scope="col">Due</th><th scope="col">Action</th></tr>
      </thead>
      <tbody>
        <tr><th scope="row">The Quiet Channel</th><td>24 Dec 2026</td><td><button type="button" aria-label="Renew The Quiet Channel">Renew</button></td></tr>
        <tr><th scope="row">Field Notes on Tides</th><td>02 Jan 2027</td><td><button type="button" aria-label="Renew Field Notes on Tides">Renew</button></td></tr>
      </tbody>
    </table>
    <p class="muted">Data is example content. <span aria-hidden="true">★</span> marks staff picks.</p>
  </section>
</main>
<footer>
  <p><a href="#account">Contact the library desk</a> · <a href="#main">Back to content</a></p>
</footer>
</body>
</html>
```

What WCAG 2.2 added that older checklists miss:

```text
New in WCAG 2.2 (AA unless noted):
2.4.11 Focus Not Obscured (Minimum): the focused control is not hidden by sticky headers or banners.
2.5.7 Dragging Movements: every drag action has a single-pointer alternative (buttons, inputs).
2.5.8 Target Size (Minimum): pointer targets at least 24x24 CSS px or spaced so a 24 px circle does not overlap another.
3.2.6 Consistent Help: help mechanisms (contact, chat, phone) stay in the same relative place across pages.
3.3.7 Redundant Entry: do not ask for the same information twice in one process; offer autofill or carry it over.
3.3.8 Accessible Authentication (Minimum): no cognitive test to sign in; allow paste and password managers.
```

## Step-by-Step
1. Freeze the scope: list pages, states, viewports and languages to audit, and record the WCAG 2.2 AA target.
2. Run the static linter on each page; fix structure, names, labels and headings before manual testing.
3. Do the keyboard-only pass: skip link first, logical Tab order, visible focus, Enter/Space activation, Escape and focus return for dialogs.
4. Zoom to 200 % and set the viewport to 320 px; check reflow, text spacing overrides and that nothing is cut off or hidden.
5. Run a screen-reader smoke pass: landmarks, headings, form labels and errors, status announcements, images.
6. Measure contrast on computed colors for text, borders, icons and focus rings in every state; check reduced motion and timing.
7. Fill the findings table, rate severity, mark each item verified or needs manual check, and say explicitly which passes were not performed.

## Validation
- The linter exits 0 on the specimen and exits 1 naming the line for a missing `lang`, missing `alt`, unlabelled input, unnamed button or link, a second `<h1>`, a skipped heading level, positive `tabindex` or a missing skip link.
- A keyboard-only pass reaches every control in visual order, shows a visible focus ring and can leave every dialog or menu.
- At 320 px and 200 % zoom the page scrolls in one dimension, and text remains readable with changed spacing.
- Every finding in the table names a WCAG 2.2 criterion, a location, evidence and whether it was verified; the report states what was not tested.
- This is a static linter and a manual checklist, not a certification; conformance requires a complete audit including assistive technology users.

## Troubleshooting
- The linter flags an input that looks labelled: the label must come before the input with a matching `for`/`id`, or the input needs `aria-label`/`aria-labelledby`.
- A custom dropdown is unreachable by keyboard: replace it with `<select>` or add `tabindex="0"`, Enter/Space/arrow handling, `aria-expanded` and focus management.
- The focus ring disappears on dark headers: style `:focus-visible` with a ring that has 3:1 contrast on every surface, or a two-tone outline.
- The skip link does not move focus: point it at a container with `tabindex="-1"` (`<main id="main" tabindex="-1">`).
- Zoom breaks the layout: replace fixed heights and pixel widths on text containers with `min-height`, `max-inline-size` and wrapping.
- The screen reader reads an icon as "star" or "image": add `alt=""` or `aria-hidden="true"` to decorative icons and check the accessible name of icon buttons.

## Primary Sources
- [W3C/WAI: WCAG 2.2 Understanding documents](https://www.w3.org/WAI/WCAG22/Understanding/) · [Non-text Content (1.1.1)](https://www.w3.org/WAI/WCAG22/Understanding/non-text-content.html) · [Info and Relationships (1.3.1)](https://www.w3.org/WAI/WCAG22/Understanding/info-and-relationships.html)
- [Keyboard (2.1.1)](https://www.w3.org/WAI/WCAG22/Understanding/keyboard.html) · [No Keyboard Trap (2.1.2)](https://www.w3.org/WAI/WCAG22/Understanding/no-keyboard-trap.html) · [Bypass Blocks (2.4.1)](https://www.w3.org/WAI/WCAG22/Understanding/bypass-blocks.html) · [Focus Visible (2.4.7)](https://www.w3.org/WAI/WCAG22/Understanding/focus-visible.html)
- [Focus Not Obscured (2.4.11)](https://www.w3.org/WAI/WCAG22/Understanding/focus-not-obscured-minimum.html) · [Dragging Movements (2.5.7)](https://www.w3.org/WAI/WCAG22/Understanding/dragging-movements.html) · [Target Size (2.5.8)](https://www.w3.org/WAI/WCAG22/Understanding/target-size-minimum.html)
- [Consistent Help (3.2.6)](https://www.w3.org/WAI/WCAG22/Understanding/consistent-help.html) · [Redundant Entry (3.3.7)](https://www.w3.org/WAI/WCAG22/Understanding/redundant-entry.html) · [Accessible Authentication (3.3.8)](https://www.w3.org/WAI/WCAG22/Understanding/accessible-authentication-minimum.html)
- [Name, Role, Value (4.1.2)](https://www.w3.org/WAI/WCAG22/Understanding/name-role-value.html) · [Status Messages (4.1.3)](https://www.w3.org/WAI/WCAG22/Understanding/status-messages.html) · [MDN: ARIA](https://developer.mozilla.org/en-US/docs/Web/Accessibility/ARIA)
