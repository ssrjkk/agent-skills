---
name: design-spec-md
description: "Write verifiable Markdown design handoffs with scenarios, states, tokens, and accessibility acceptance criteria."
category: design
tags: [design, spec, markdown, ui-ux, tokens, a11y, responsive, frontend]
models: [sonnet, opus, gpt-6, gemini-3, glm-5]
version: 1.1.0
created: 2026-10-24
updated: 2026-12-13
author: ssrjkk
---

# Design Spec in Markdown

> A 1-page contract describing what the user must see and do, with observable checks.

## Quick Start
Use a new directory. Save the specimen as `design-spec.md` and the optional local checker as `check_spec.py`.

## When to Use
- Handoff of forms, responsive sections and UI state changes.
- Design review where acceptance should not depend on adjectives.

## Best Practices
- Distinguish a product target from measured results. Put event and numerator/denominator in a metric definition.
- Describe only states that actually exist, including recovery paths. Refer to existing semantic tokens or give explicit fallback values for a standalone spec.
- WCAG 2.2 AA text contrast is 4.5:1 for normal text and 3:1 for large text, with exceptions. Target Size (Minimum) uses 24 CSS px and exceptions; 44 CSS px below is a design requirement, not AA.

## Dependencies
Markdown needs no special runtime. The optional checker uses Python 3.10+ and the standard library.

## Examples
The versioned template keeps stable English headings; the team can write the body in either language.

`design-spec.md`

```markdown
# Design spec: Notification preferences
## Goal
A signed-in reader can turn off weekly email without disabling security notices.
## Audience
Keyboard and mobile users; the account already has an email address.
## Tokens
- Surface #FFFFFF; text #17212B; action #174A80 with white text; focus #174A80 on white.
- 16px system text, 1.5 line height; spacing 8/16/24px; controls at least 44px high.
## States
- Ready: one labeled checkbox, one Save button, and text saying security notices stay on.
- Saving: keep selections and focus, show “Saving…” in the status region, suppress duplicate saves.
- Saved: announce “Preferences saved” without moving focus.
- Failure: keep choices, announce “Preferences not saved”, and allow retry.
## Responsive
- At 320 CSS px, stack controls, wrap labels and avoid page-level horizontal scrolling.
- At 720 CSS px and above, keep content under 44rem and preserve the same reading order.
## Accessibility
- Use native checkbox/button semantics. Clearly visible keyboard focus stays unobscured.
- Announce saves through role=status. For failed saves use a clear accessible error message.
- Test with keyboard, zoom and one supported screen reader; don't rely on color alone.
## Acceptance
- [ ] S1: Toggle Weekly email with Space, activate Save, hear success, reload and see it off.
- [ ] S2: Simulate a failed save, retain the selection, and retry without losing focus.
- [ ] S3: At 320 CSS px and 200% text zoom separately, no clipping or inaccessible controls.
## Out of scope
Changing the email address, unsubscribe links, and editing rules for security alerts.
```

`check_spec.py`

```python
import re
import sys
from pathlib import Path

required = {
    "Goal", "Audience", "Tokens", "States", "Responsive",
    "Accessibility", "Acceptance", "Out of scope",
}
text = Path(sys.argv[1]).read_text(encoding="utf-8")
headings = set(re.findall(r"^## ([^#\n]+)$", text, re.MULTILINE))
missing = required - headings
if missing:
    raise SystemExit("Missing headings: " + ", ".join(sorted(missing)))

acceptance = re.search(r"^## Acceptance\n(.*?)(?=^## |\Z)", text, re.MULTILINE | re.DOTALL)
items = re.findall(r"^- \[[ xX]\] (S\d+):\s+\S.*$", acceptance[1] if acceptance else "", re.MULTILINE)
if set(items) != {"S1", "S2", "S3"} or len(items) != 3:
    raise SystemExit("Expected exactly one checkbox each for S1, S2 and S3")
print("Structure OK")
```

## Step-by-Step
1. Give each scenario an ID.
2. Agree on observable acceptance conditions.
3. Run the structure check locally; separately test the implemented UI against each scenario.

```bash
python3 check_spec.py design-spec.md
```

## Validation
The example prints `Structure OK`. Delete the `States` section or an acceptance item and it must fail with a nonzero exit. This does not measure usability, test assistive technology or certify WCAG.

## Troubleshooting
If the checklist passes but the UI is wrong, add a fixture or a criterion describing the exact screen change. Don't add section names to make an incomplete spec pass.

[WCAG 2.2](https://www.w3.org/TR/WCAG22/) · [CommonMark](https://spec.commonmark.org/)
