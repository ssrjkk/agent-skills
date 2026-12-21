---
name: dark-mode-tokens
description: "Design a real dark theme with semantic color tokens, contrast-verified pairs in both modes and predictable theme switching."
category: design
tags: [dark-mode, theming, design-tokens, color, contrast, css, accessibility]
models: [sonnet, opus, gpt-6, gemini-3, glm-5]
version: 1.0.0
created: 2026-12-21
updated: 2026-12-21
author: ssrjkk
---

# Dark Mode Tokens

> Dark mode is not inverted colors. It is a second palette with the same semantic names and its own contrast proof.

## Quick Start
1. Name the semantic tokens first: surfaces, text, border, accent, focus and status colors. Components may only reference these names.
2. Define a light and a dark value for each token and run the contrast audit from Examples on both palettes.
3. Ship `theme.css` with `light-dark()` pairs, wire the system default and an optional saved toggle, then re-run the audit and check both modes in the browser.

## When to Use
- When "dark mode" currently means `filter: invert(1)`, hard-coded hex values in components, or pure white text on pure black.
- When the product needs a theme toggle that respects the system preference, survives a reload and does not flash the wrong theme on first paint.
- When status colors, borders and focus rings were only checked in the light palette.
- For the token system around themes see `design/ui-ux-system-pro`; for picking the palette direction see `design/design-taste-direction`; for color science behind the choices see the external `color-expert` skill listed in `design/design-reference-stack`.

## Best Practices
- **Semantic names, two values.** Components use `--surface`, `--surface-raised`, `--ink`, `--ink-muted`, `--border`, `--accent`, `--on-accent`, `--focus`, `--danger`, `--success`, `--warning`; primitives (`--blue-600`) never appear in component rules. One `light-dark(light, dark)` pair per token keeps both palettes in one place.
- **Design dark on purpose.** Use deep tinted surfaces (near `#0f141b`–`#1a222d`) instead of pure black, and off-white ink (`#e9eef5`) instead of `#ffffff` to reduce halation. Elevation in dark mode is a lighter surface step plus a border, not a heavier shadow.
- **Prove every pair.** Check real token pairs with the WCAG contrast formula: 4.5:1 for body text, 3:1 for large text, focus indicators, meaningful borders and icons. Muted text must pass 4.5:1 against every surface it sits on, including raised cards.
- **Flip hue and lightness, not only lightness.** Accent and status colors need separate dark values (for example a lighter blue on a dark surface with dark text on top). Check danger, success and warning text in both themes.
- **Let the browser know the scheme.** Set `color-scheme: light dark` on `:root` and override it to `light` or `dark` when the user chooses; this fixes native controls, scrollbars and form widgets.
- **System first, toggle second.** Default to `prefers-color-scheme`; a manual choice sets `data-theme` on `<html>`, is stored in `localStorage` inside `try/catch` (storage can be blocked) and is applied by a tiny inline script in `<head>` before first paint so no flash occurs. Use a fixed-label toggle button with `aria-pressed`.
- **Audit what color does not cover.** Images and illustrations, charts, code blocks, shadows, overlays and disabled states: check each in both modes. In forced-colors mode rely on system colors and borders, not background images.
- **Test states in both themes.** Hover, focus-visible, active, disabled, error and loading must remain distinguishable on light and dark surfaces.

## Dependencies
A current browser with `light-dark()` support (or a token override fallback for older ones). The audit needs Python 3.10+ and no packages.

## Examples

The token contract: every name has a light and a dark value, and components use only these names.

```text
token           role                                     light     dark
--surface       page background                          #ffffff   #0f141b
--surface-raised cards, menus, inputs on the page        #f3f5f8   #1a222d
--ink           primary text                             #131820   #e9eef5
--ink-muted     secondary text and metadata              #4d5868   #a9b5c6
--border        dividers and control outlines            #7d8999   #62728a
--accent        primary action fill                      #1b4fd8   #93b7ff
--on-accent     text and icons on the accent             #ffffff   #0a1730
--focus         focus ring on both surfaces              #1b4fd8   #f2c94c
--danger        error text                               #b42318   #ff9d92
--success       success text                             #116944   #6fe0a6
--warning       warning text                             #8a4b00   #f3c46b
```

The contrast audit for both palettes: exit code 1 names every failing pair and the ratio it needs.

```python
import re

THEMES = {
    "light": {
        "surface": "#ffffff", "surface-raised": "#f3f5f8", "ink": "#131820", "ink-muted": "#4d5868",
        "border": "#7d8999", "accent": "#1b4fd8", "on-accent": "#ffffff", "focus": "#1b4fd8",
        "danger": "#b42318", "success": "#116944", "warning": "#8a4b00",
    },
    "dark": {
        "surface": "#0f141b", "surface-raised": "#1a222d", "ink": "#e9eef5", "ink-muted": "#a9b5c6",
        "border": "#62728a", "accent": "#93b7ff", "on-accent": "#0a1730", "focus": "#f2c94c",
        "danger": "#ff9d92", "success": "#6fe0a6", "warning": "#f3c46b",
    },
}

PAIRS = (
    # foreground token, background token, minimum ratio (WCAG 2.2: 4.5 for text, 3 for non-text)
    ("ink", "surface", 4.5), ("ink", "surface-raised", 4.5),
    ("ink-muted", "surface", 4.5), ("ink-muted", "surface-raised", 4.5),
    ("on-accent", "accent", 4.5), ("focus", "surface", 3.0), ("focus", "surface-raised", 3.0),
    ("border", "surface", 3.0), ("danger", "surface", 4.5), ("success", "surface", 4.5), ("warning", "surface", 4.5),
)


def contrast(foreground: str, background: str) -> float:
    def luminance(color: str) -> float:
        if not re.fullmatch(r"#[0-9a-fA-F]{6}", color):
            raise ValueError("Expected #RRGGBB")
        channels = [int(color[i:i + 2], 16) / 255 for i in (1, 3, 5)]
        r, g, b = [v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4 for v in channels]
        return 0.2126 * r + 0.7152 * g + 0.0722 * b

    high, low = sorted((luminance(foreground), luminance(background)), reverse=True)
    return (high + 0.05) / (low + 0.05)


def audit(themes: dict[str, dict[str, str]]) -> list[str]:
    problems: list[str] = []
    for theme, tokens in themes.items():
        for fg, bg, minimum in PAIRS:
            missing = fg if fg not in tokens else bg if bg not in tokens else None
            if missing:
                problems.append(f"{theme}: missing token {missing}")
                continue
            ratio = contrast(tokens[fg], tokens[bg])
            if ratio < minimum:
                problems.append(f"{theme}: {fg} on {bg} is {ratio:.2f}:1, needs {minimum}:1")
    return problems


if __name__ == "__main__":
    problems = audit(THEMES)
    print("\n".join(problems) if problems else "All token pairs pass")
    raise SystemExit(1 if problems else 0)
```

`theme.css`: one `light-dark()` pair per token, the scheme follows the system until the user chooses, and components only read semantic names.

```css
:root {
  color-scheme: light dark;
  --surface: light-dark(#ffffff, #0f141b);
  --surface-raised: light-dark(#f3f5f8, #1a222d);
  --ink: light-dark(#131820, #e9eef5);
  --ink-muted: light-dark(#4d5868, #a9b5c6);
  --border: light-dark(#7d8999, #62728a);
  --accent: light-dark(#1b4fd8, #93b7ff);
  --on-accent: light-dark(#ffffff, #0a1730);
  --focus: light-dark(#1b4fd8, #f2c94c);
  --danger: light-dark(#b42318, #ff9d92);
  --success: light-dark(#116944, #6fe0a6);
  --warning: light-dark(#8a4b00, #f3c46b);
}
:root[data-theme="light"] { color-scheme: light; }
:root[data-theme="dark"] { color-scheme: dark; }
*, *::before, *::after { box-sizing: border-box; }
body { margin: 0; background: var(--surface); color: var(--ink); font: 1rem/1.6 system-ui, sans-serif; }
main { max-inline-size: 44rem; margin-inline: auto; padding: 1.25rem; }
h1 { font-size: 1.6rem; line-height: 1.2; }
.muted { color: var(--ink-muted); }
.card { background: var(--surface-raised); border: 1px solid var(--border); border-radius: .75rem; padding: 1rem; margin-block: 1rem; }
.badge { display: inline-block; padding: .15rem .55rem; border-radius: 999px; border: 1px solid currentColor; font-size: .875rem; }
.success { color: var(--success); }
.warning { color: var(--warning); }
button { min-block-size: 44px; min-inline-size: 44px; padding: .5rem 1.1rem; border-radius: .5rem; border: 1px solid var(--accent); background: var(--accent); color: var(--on-accent); font: inherit; cursor: pointer; }
button:focus-visible { outline: 3px solid var(--focus); outline-offset: 2px; }
button[aria-pressed="true"] { border-style: double; border-width: 3px; }
```

`index.html`: the inline script applies a saved choice before first paint; with no saved choice the system theme is used and the toggle starts in the matching state.

```html
<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Dark mode tokens: specimen</title>
<link rel="stylesheet" href="theme.css">
<script>
  // Apply the saved choice before first paint so the page never flashes the wrong theme.
  try {
    const saved = localStorage.getItem("theme");
    if (saved === "light" || saved === "dark") document.documentElement.dataset.theme = saved;
  } catch (error) {
    /* storage can be blocked; the system preference still applies */
  }
</script>
</head>
<body>
<main>
  <h1>Reading list</h1>
  <p class="muted">The toggle stores your choice on this device. With no choice, the system theme applies.</p>
  <button type="button" id="theme-toggle" aria-pressed="false">Dark theme</button>
  <p id="status" role="status"></p>
  <section class="card" aria-labelledby="card-title">
    <h2 id="card-title">The Quiet Channel</h2>
    <p class="muted">12 articles · last updated 21 December 2026</p>
    <p>Surfaces step up from the page instead of shadows: raised cards are lighter in dark mode and darker in light mode.</p>
    <p><span class="badge success">Synced</span> <span class="badge warning">Check source</span></p>
  </section>
</main>
<script>
  const root = document.documentElement;
  const toggle = document.querySelector("#theme-toggle");
  const status = document.querySelector("#status");
  const media = matchMedia("(prefers-color-scheme: dark)");

  function currentTheme() {
    return root.dataset.theme || (media.matches ? "dark" : "light");
  }

  function syncButton() {
    toggle.setAttribute("aria-pressed", String(currentTheme() === "dark"));
  }

  toggle.addEventListener("click", () => {
    const next = currentTheme() === "dark" ? "light" : "dark";
    root.dataset.theme = next;
    try { localStorage.setItem("theme", next); } catch (error) { /* storage blocked */ }
    status.textContent = next === "dark" ? "Dark theme applied and saved on this device." : "Light theme applied and saved on this device.";
    syncButton();
  });

  media.addEventListener("change", syncButton);
  syncButton();
</script>
</body>
</html>
```

## Step-by-Step
1. List every color the interface uses today and map each one to a semantic token; delete component-level hex values.
2. Fill light and dark columns in the token table, designing the dark surfaces, ink and accents separately rather than inverting.
3. Run the contrast audit; adjust tokens until both palettes pass every pair, including muted text on raised surfaces.
4. Write `theme.css` with one `light-dark()` pair per token and `color-scheme`; keep components reading only semantic names.
5. Add the pre-paint script, the saved choice and a fixed-label toggle with `aria-pressed`; confirm the system default and no flash on reload.
6. Check the result in both themes at 320 px and desktop width: focus rings, badges, borders, images and disabled states.
7. Repeat the audit after any palette change; record the passing ratios in the pull request or design spec.

## Validation
- The audit exits 0 with `All token pairs pass` for both themes, and exits 1 naming the pair and the ratio when a value is darkened or lightened below its minimum.
- Each token in `theme.css` has the same light and dark value as the audited table; no component rule uses a raw hex color.
- With no saved choice the page follows `prefers-color-scheme`; after a toggle the choice survives reload, `aria-pressed` matches the active theme, and the first paint shows the saved theme.
- Body text is at least 4.5:1, and focus rings, borders and icons at least 3:1 against the surfaces they appear on, in both modes.
- This is a token-level contrast check and a browser specimen, not a screen-reader, forced-colors or full WCAG conformance audit.

## Troubleshooting
- The page flashes white before turning dark: the saved theme must be read in an inline script in `<head>` before the stylesheet paints, not in a deferred module at the end of `<body>`.
- Native selects and scrollbars stay light in dark mode: set `color-scheme` on `:root` for each theme; `light-dark()` alone is not enough.
- Muted text passes on the page but fails on cards: audit `--ink-muted` against `--surface-raised` too, and raise its lightness in dark mode.
- Shadows disappear on dark surfaces: separate layers with a lighter surface step and a 1 px border instead of a larger shadow.
- A token is missing in the dark palette: keep both values in one `light-dark()` pair so a missing half fails loudly instead of falling back to light text.
- Older browsers lack `light-dark()`: provide a plain custom-property override for `[data-theme="dark"]` and inside `@media (prefers-color-scheme: dark)` as a fallback.

## Primary Sources
- [W3C/WAI: Contrast (Minimum) (SC 1.4.3)](https://www.w3.org/WAI/WCAG22/Understanding/contrast-minimum.html) · [Non-text Contrast (SC 1.4.11)](https://www.w3.org/WAI/WCAG22/Understanding/non-text-contrast.html)
- [MDN: light-dark()](https://developer.mozilla.org/en-US/docs/Web/CSS/Reference/Values/color_value/light-dark) · [MDN: color-scheme](https://developer.mozilla.org/en-US/docs/Web/CSS/color-scheme)
- [MDN: prefers-color-scheme](https://developer.mozilla.org/en-US/docs/Web/CSS/Reference/At-rules/@media/prefers-color-scheme) · [MDN: forced-colors](https://developer.mozilla.org/en-US/docs/Web/CSS/@media/forced-colors)
- [W3C/WAI: Focus Visible (SC 2.4.7)](https://www.w3.org/WAI/WCAG22/Understanding/focus-visible.html)
