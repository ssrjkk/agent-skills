---
name: form-ux-audit
description: "Audit and rebuild a web form so labels, validation timing, errors, autofill tokens and pending states work with a keyboard and a screen reader."
category: design
tags: [forms, design, ux, validation, autofill, accessibility, frontend]
models: [sonnet, opus, gpt-6, gemini-3, glm-5]
version: 1.0.0
created: 2026-12-21
updated: 2026-12-21
author: ssrjkk
---

# Form UX Audit

> A form is judged by its worst moment: the error, the wait, or the field the browser refused to autofill.

## Quick Start
1. List every field with its label, hint, error text, `type`, `autocomplete` and `inputmode` in one table.
2. Check the table against the rules below: persistent labels, specific errors, native autofill tokens, a pending state.
3. Save the checks as `fields.py` from Examples, run it, then rebuild the markup with the form contract in place.

## When to Use
- When a form shows errors only as a red border, clears answers on failure, or validates on every keystroke.
- When signup, checkout, booking or settings forms feel slow because the browser does not autofill them.
- When the submit button can be double-clicked, or a pending request leaves the user without feedback.
- For framework wiring of React 19 form Actions see `frontend/react-19`; for the page around the form use `design/landing-page-pro`.

## Best Practices
- **Labels stay visible.** Every control has a `<label for>` outside the field; placeholders are examples, never labels. Mark required fields in the label text, not with a colour or a bare asterisk, and link hints with `aria-describedby`.
- **Validate late, then early.** On the first pass validate a field on blur (only when the user typed something) and everything on submit; after a field already shows an error, re-validate it on every input so the error clears the moment it is fixed.
- **Errors explain the fix.** Put one message per field next to it, set `aria-invalid="true"` and link the message with `aria-describedby`. On a failed submit, show an error summary with links to the fields and move focus to it — do not rely on colour alone or on a toast.
- **Never destroy answers.** Keep every value after a failed submit or a validation error; do not reset the form, and do not disable fields while the error is shown.
- **Use native autofill tokens.** `autocomplete="name|email|tel|postal-code|street-address|cc-number|current-password|new-password|one-time-code"`, `type="email|tel|number"` and `inputmode="numeric|decimal|tel|email"` so mobile keyboards and password managers do the right thing. Use `autocomplete="off"` only where autofill would be wrong, such as seat counts.
- **Name the pending state.** Disable only the submit button, keep it in place, change its text ("Reserving…"), set `aria-busy` on the form, prevent double submission and announce the result in a `role="status"` region. Keep the button at least 44 px high with a visible focus ring.
- **One column, logical order.** Group related controls in `<fieldset>` with a `<legend>`; keep tab order equal to visual order; do not split one question into side-by-side boxes.
- **Confirm before harm.** For payments or destructive actions, show a review step or confirmation and give the user a way back without losing input.

## Dependencies
A current browser for the specimen. The checks need Python 3.10+ and no packages.

## Examples

Timing rules that the specimen implements:

```text
before the first submit: validate a field on blur, only when it is not empty
after a field shows an error: re-validate on input so the error clears as soon as it is fixed
on submit: validate every field, focus the error summary, keep all answers
while submitting: disable only the submit button, change its label, set aria-busy, announce the result
```

What a helpful message looks like:

```text
Good: "Enter an email like name@company.com."    says what to type
Good: "Enter a whole number from 1 to 6."         states the accepted range
Bad:  "Invalid input." / "Error 422."             blames the user or the server
Rules: one problem per message, next to its field, linked with aria-describedby, and repeated in the error summary.
```

A dependency-free field audit and validator: exit code 1 lists every field or answer that breaks the contract.

```python
import re

FIELDS = (
    {"name": "full_name", "type": "text", "autocomplete": "name", "label": "Full name"},
    {"name": "email", "type": "email", "autocomplete": "email", "label": "Work email"},
    {"name": "seats", "type": "number", "autocomplete": "off", "inputmode": "numeric", "label": "Seats"},
)


def audit_fields(fields=FIELDS) -> list[str]:
    problems: list[str] = []
    for field in fields:
        if not str(field.get("label", "")).strip():
            problems.append(f"{field['name']}: missing persistent label")
        if field.get("type") == "email" and field.get("autocomplete") != "email":
            problems.append(f"{field['name']}: autocomplete should be email")
        if field.get("type") == "tel" and field.get("autocomplete") != "tel":
            problems.append(f"{field['name']}: autocomplete should be tel")
        if field.get("type") == "number" and field.get("inputmode") != "numeric":
            problems.append(f"{field['name']}: inputmode should be numeric")
    return problems


def validate(answers: dict[str, str]) -> dict[str, str]:
    errors: dict[str, str] = {}
    if not answers.get("full_name", "").strip():
        errors["full_name"] = "Enter the name for the badge."
    email = answers.get("email", "").strip()
    if not email:
        errors["email"] = "Enter your work email so we can send the ticket."
    elif not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email):
        errors["email"] = "Enter an email like name@company.com."
    seats = answers.get("seats", "").strip()
    if not seats.isdigit() or not 1 <= int(seats) <= 6:
        errors["seats"] = "Enter a whole number from 1 to 6."
    return errors


if __name__ == "__main__":
    problems = audit_fields() + [f"{name}: {message}" for name, message in validate({"full_name": "", "email": "name@", "seats": "9"}).items()]
    print("\n".join(problems) if problems else "Form OK")
    raise SystemExit(1 if problems else 0)
```

A runnable specimen: save as `index.html`. It keeps labels visible, validates on blur and submit, focuses the error summary, keeps answers and shows a pending state without a real network call.

```html
<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Workshop registration: form specimen</title>
<style>
  *, *::before, *::after { box-sizing: border-box; }
  body { margin: 0; font: 1rem/1.5 system-ui, sans-serif; color: #16202c; background: #f5f7fa; }
  main { max-inline-size: 34rem; margin-inline: auto; padding: 1rem; }
  h1 { font-size: 1.6rem; line-height: 1.2; }
  .field { margin-block-end: 1.1rem; }
  label { display: block; font-weight: 600; margin-block-end: .25rem; }
  .hint { margin: 0 0 .3rem; color: #44526a; font-size: .925rem; }
  input { inline-size: 100%; min-block-size: 44px; padding: .5rem .65rem; font: inherit; border: 1px solid #6b7890; border-radius: .5rem; background: #fff; color: inherit; }
  input[aria-invalid="true"] { border-color: #b42318; border-inline-start-width: .4rem; }
  input:focus-visible, a:focus-visible, button:focus-visible { outline: 3px solid #1b4fd8; outline-offset: 2px; }
  .error { margin: .35rem 0 0; color: #b42318; font-weight: 600; }
  .summary { border: 2px solid #b42318; border-radius: .5rem; padding: .75rem 1rem; margin-block-end: 1rem; background: #fdf1ef; }
  .summary h2 { font-size: 1.05rem; margin: 0 0 .25rem; }
  .summary ul { margin: 0; padding-inline-start: 1.2rem; }
  .summary a { color: #8f1c13; }
  button { min-block-size: 44px; padding: .5rem 1.1rem; border-radius: .5rem; border: 1px solid #1b4fd8; background: #1b4fd8; color: #fff; font: inherit; cursor: pointer; }
  button:disabled { background: #fff; color: #1b4fd8; border-style: dashed; cursor: progress; }
  #status { min-block-size: 1.5rem; font-weight: 600; }
</style>
</head>
<body>
<main>
  <h1>Workshop registration</h1>

  <div id="summary" class="summary" role="alert" tabindex="-1" hidden>
    <h2 id="summary-title"></h2>
    <ul id="summary-list"></ul>
  </div>

  <form id="registration" novalidate>
    <div class="field">
      <label for="full_name">Full name</label>
      <p class="hint" id="full_name_hint">As it should appear on the badge.</p>
      <input id="full_name" name="full_name" type="text" autocomplete="name" required aria-describedby="full_name_hint full_name_error">
      <p class="error" id="full_name_error" hidden></p>
    </div>
    <div class="field">
      <label for="email">Work email</label>
      <p class="hint" id="email_hint">We send the ticket here.</p>
      <input id="email" name="email" type="email" autocomplete="email" inputmode="email" required aria-describedby="email_hint email_error">
      <p class="error" id="email_error" hidden></p>
    </div>
    <div class="field">
      <label for="seats">Seats (1 to 6)</label>
      <p class="hint" id="seats_hint">One seat per colleague; you can add more later.</p>
      <input id="seats" name="seats" type="number" autocomplete="off" inputmode="numeric" min="1" max="6" step="1" required aria-describedby="seats_hint seats_error">
      <p class="error" id="seats_error" hidden></p>
    </div>
    <button type="submit" id="submit">Reserve seats</button>
    <p id="status" role="status"></p>
  </form>
</main>
<script>
  const form = document.querySelector("#registration");
  const summary = document.querySelector("#summary");
  const summaryTitle = document.querySelector("#summary-title");
  const summaryList = document.querySelector("#summary-list");
  const status = document.querySelector("#status");
  const submit = document.querySelector("#submit");
  const inputs = [...form.querySelectorAll("input")];

  function messageFor(input) {
    const value = input.value.trim();
    if (input.name === "full_name") return value ? "" : "Enter the name for the badge.";
    if (input.name === "email") {
      if (!value) return "Enter your work email so we can send the ticket.";
      return /^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(value) ? "" : "Enter an email like name@company.com.";
    }
    return /^[1-6]$/.test(value) ? "" : "Enter a whole number from 1 to 6.";
  }

  function renderError(input, message) {
    const error = document.querySelector(`#${input.id}_error`);
    error.textContent = message;
    error.hidden = !message;
    if (message) input.setAttribute("aria-invalid", "true");
    else input.removeAttribute("aria-invalid");
  }

  function validateField(input) {
    const message = messageFor(input);
    renderError(input, message);
    return message;
  }

  form.addEventListener("focusout", (event) => {
    if (event.target.matches("input") && event.target.value.trim()) validateField(event.target);
  });

  form.addEventListener("input", (event) => {
    if (event.target.matches("input") && event.target.getAttribute("aria-invalid") === "true") validateField(event.target);
  });

  form.addEventListener("submit", async (event) => {
    event.preventDefault();
    const failed = inputs.map((input) => [input, validateField(input)]).filter(([, message]) => message);
    if (failed.length) {
      summaryTitle.textContent = `Check ${failed.length} ${failed.length === 1 ? "field" : "fields"}`;
      summaryList.replaceChildren(...failed.map(([input, message]) => {
        const item = document.createElement("li");
        const link = document.createElement("a");
        link.href = `#${input.id}`;
        link.textContent = `${input.labels[0].textContent}: ${message}`;
        item.append(link);
        return item;
      }));
      summary.hidden = false;
      summary.focus();
      return;
    }
    summary.hidden = true;
    submit.disabled = true;
    submit.textContent = "Reserving…";
    form.setAttribute("aria-busy", "true");
    await new Promise((resolve) => setTimeout(resolve, 600));
    form.removeAttribute("aria-busy");
    submit.disabled = false;
    submit.textContent = "Reserve seats";
    status.textContent = `Reserved for ${document.querySelector("#email").value.trim()}. The ticket is on its way.`;
  });
</script>
</body>
</html>
```

## Step-by-Step
1. Inventory every field: label, hint, error text, `type`, `autocomplete`, `inputmode`, required flag.
2. Run the field audit; fix labels, autofill tokens and input modes before touching validation code.
3. Rewrite error messages so each one names the fix; move them next to their fields and link them with `aria-describedby`.
4. Implement the timing from the rules: blur for touched fields, input after an error, full validation on submit.
5. Add the error summary with links to fields, make it focusable and focus it on a failed submit; keep all answers.
6. Add the pending state on the submit button only, block double submission, announce success in `role="status"`.
7. Test with the keyboard alone, with autofill, with a screen reader if available, at 320 px and at 200 % zoom.

## Validation
- `audit_fields()` returns no problems on the field list and flags a missing label, a wrong `autocomplete` or a missing `inputmode`.
- `validate()` returns three specific messages for the sample bad answers and an empty dict for valid ones; the specimen shows the same texts.
- The specimen focuses the summary after a failed submit, links reach each field, answers survive the error, and the pending button prevents a second submit.
- Keyboard order follows the visual order, every control has a visible focus ring, labels stay visible when the field is filled.
- This is a browser smoke specimen, not a claim of WCAG conformance or a payment-security review.

## Troubleshooting
- Errors appear while the user is still typing the first time: move the check from `input` to `blur` until the field has been submitted or already shows an error.
- Autofill fills the wrong field: correct the `autocomplete` token and `name`; do not add hidden fields that confuse password managers.
- The error summary is skipped by screen readers: keep `role="alert"` or `role="status"` on it and only fill it on submit; make it focusable with `tabindex="-1"`.
- Native validation bubbles cover your messages: add `novalidate` to the form and keep the `type`, `required` and `min`/`max` attributes for keyboards and semantics.
- The button stays disabled after a network error: re-enable it in the error path, keep the answers and show the error inside the form.

## Primary Sources
- [W3C/WAI: Labels or Instructions (SC 3.3.2)](https://www.w3.org/WAI/WCAG22/Understanding/labels-or-instructions.html)
- [W3C/WAI: Error Identification (SC 3.3.1)](https://www.w3.org/WAI/WCAG22/Understanding/error-identification.html)
- [W3C/WAI: Error Suggestion (SC 3.3.3)](https://www.w3.org/WAI/WCAG22/Understanding/error-suggestion.html)
- [W3C/WAI: Error Prevention (SC 3.3.4)](https://www.w3.org/WAI/WCAG22/Understanding/error-prevention-legal-financial-data.html)
- [MDN: autocomplete attribute](https://developer.mozilla.org/en-US/docs/Web/HTML/Reference/Attributes/autocomplete) · [WHATWG: autofill](https://html.spec.whatwg.org/multipage/form-control-infrastructure.html#autofill)
