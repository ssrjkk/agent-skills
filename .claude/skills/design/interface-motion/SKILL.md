---
name: interface-motion
description: "Design interface motion with intent: duration and easing tokens, transform-origin, interruptible transitions and a reduced-motion path."
category: design
tags: [motion, animation, design, css, micro-interactions, accessibility, frontend]
models: [sonnet, opus, gpt-6, gemini-3, glm-5]
version: 1.0.0
created: 2026-12-21
updated: 2026-12-21
author: ssrjkk
---

# Interface Motion

> Motion is not decoration. It explains what changed, where it came from and where it went — in under a quarter of a second.

## Quick Start
1. Name what each animation explains (state change, origin, continuity) and delete the ones with no answer.
2. Pick duration and easing from the token table in Examples, run the audit and paste the printed `--motion-*` properties into `motion.css`.
3. Check the specimen at normal speed, in slow motion and with reduced motion enabled; interrupt every transition mid-flight.

## When to Use
- When hover, press, open or close transitions feel either instant and jarring or slow and rubbery.
- When an element pops out of the wrong corner, restarts from zero on every click, or ignores `prefers-reduced-motion`.
- When adding menus, popovers, toggles, tabs, drawers or list reordering to a web interface.
- For the visual direction behind the motion see `design/design-taste-direction`; for full launch films and kinetic type see `media/cinetic-studio`.

## Best Practices
- **Explain a change.** Entering elements arrive from the direction they logically come from; exiting elements leave faster than they arrived. Static hierarchy comes first: if the motion disappears and the interface still makes sense, the motion was decoration.
- **Durations from a small scale.** Press and hover feedback: 60–150 ms. Exits: 100–300 ms. Entrances and moves: 150–400 ms. Distance and size raise the number; exits stay shorter than entrances so the interface feels responsive, not sleepy.
- **Easing by direction.** Entrances decelerate (`cubic-bezier(0.2, 0.8, 0.2, 1)`), exits accelerate (`cubic-bezier(0.4, 0, 1, 1)`), elements travelling across the screen ease at both ends (`cubic-bezier(0.4, 0, 0.2, 1)`). Linear belongs to continuous loops only: spinners, progress bars, marquees. No bounce or overshoot on functional controls.
- **Anchor the origin.** Set `transform-origin` where the change starts — the button, the click point, the row that expanded — instead of scaling every popover from the centre of the viewport.
- **Make it interruptible.** A transition must reverse from its current position when the user clicks again mid-flight. CSS transitions on the same properties do this for free; script-driven keyframes must read the current value or use `getAnimations()` so the element continues from where it is. Never disable the trigger or block pointer events while an animation runs.
- **Prefer compositor properties.** Animate `transform` and `opacity`; use `transition-behavior: allow-discrete` together with `@starting-style` to animate popovers and dialogs into and out of `display`. Do not animate `width`, `height`, `top` or `left` for normal UI transitions.
- **Reduced motion is a real path.** Under `@media (prefers-reduced-motion: reduce)` remove scale, slide, parallax and looping motion; keep an instant or short (≤ 100 ms) opacity change so the state change is still perceivable.
- **Hover is not universal.** Put `:hover` styles inside `@media (hover: hover)`, always keep a visible `:focus-visible` ring, and give touch users the same information through `:active` and persistent state.
- **Start the work, then animate.** Trigger the action on the first click; motion accompanies the state change instead of gating it. A user who clicks three times quickly should get three acknowledgements, not a queue.

## Dependencies
A current browser with popover, `@starting-style` and `allow-discrete` support for the specimen. The audit needs Python 3.10+ and no packages.

## Examples

The motion token table, saved as `motion_tokens.txt`:

```text
# name = duration | easing | role
press = 110ms | cubic-bezier(0.2, 0.8, 0.2, 1) | feedback
exit = 150ms | cubic-bezier(0.4, 0, 1, 1) | exit
enter = 220ms | cubic-bezier(0.2, 0.8, 0.2, 1) | enter
move = 280ms | cubic-bezier(0.4, 0, 0.2, 1) | move
```

The audit prints the CSS declarations and rejects durations outside their role range, linear easing on state transitions, malformed Bézier curves and exits slower than entrances:

```python
from pathlib import Path
import re
import sys

RANGES = {"feedback": (60, 150), "exit": (100, 300), "enter": (150, 400), "move": (150, 400)}
BEZIER = re.compile(r"cubic-bezier\(([^)]+)\)")


def parse(text: str) -> dict[str, tuple[int, str, str]]:
    tokens: dict[str, tuple[int, str, str]] = {}
    for line in text.splitlines():
        if "=" not in line or line.lstrip().startswith("#"):
            continue
        name, rest = (part.strip() for part in line.split("=", 1))
        duration, easing, role = (part.strip() for part in rest.split("|"))
        tokens[name] = (int(duration.removesuffix("ms")), easing, role)
    return tokens


def audit(tokens: dict[str, tuple[int, str, str]]) -> list[str]:
    problems: list[str] = []
    for name, (ms, easing, role) in tokens.items():
        low, high = RANGES.get(role, (0, 10_000))
        if not low <= ms <= high:
            problems.append(f"{name}: {ms}ms outside {low}-{high}ms for {role}")
        if easing == "linear":
            problems.append(f"{name}: linear easing blurs a state change; keep it for continuous loops only")
            continue
        match = BEZIER.fullmatch(easing)
        points = [float(value) for value in match[1].split(",")] if match else []
        if len(points) != 4 or not all(0.0 <= value <= 1.0 for value in points):
            problems.append(f"{name}: cubic-bezier needs four values in 0..1, got {easing}")
    if "exit" in tokens and "enter" in tokens and tokens["exit"][0] > tokens["enter"][0]:
        problems.append("exit: slower than enter; an exit should leave faster than an entrance arrives")
    return problems


if __name__ == "__main__":
    tokens = parse(Path(sys.argv[1]).read_text(encoding="utf-8"))
    for name, (ms, easing, _role) in tokens.items():
        print(f"--motion-{name}: {ms}ms {easing};")
    problems = audit(tokens)
    print("\n".join(problems) if problems else "Motion tokens OK")
    raise SystemExit(1 if problems else 0)
```

`motion.css`: the `--motion-*` properties are the output of the audit; the rules below show press feedback, an anchored popover that grows out of the bell, interruptible transitions and the reduced-motion path.

```css
:root {
  /* Motion tokens: printed by motion_audit.py from motion_tokens.txt. */
  --motion-press: 110ms cubic-bezier(0.2, 0.8, 0.2, 1);
  --motion-exit: 150ms cubic-bezier(0.4, 0, 1, 1);
  --motion-enter: 220ms cubic-bezier(0.2, 0.8, 0.2, 1);
  --motion-move: 280ms cubic-bezier(0.4, 0, 0.2, 1);
}
*, *::before, *::after { box-sizing: border-box; }
body { margin: 0; padding: 1rem; font: 1rem/1.5 system-ui, sans-serif; color: #16202c; background: #f5f7fa; }
main { max-inline-size: 36rem; margin-inline: auto; min-block-size: 22rem; }
h1 { font-size: 1.5rem; line-height: 1.25; }
button { min-block-size: 44px; font: inherit; }
#bell {
  padding: .5rem 1rem; border-radius: .6rem; border: 1px solid #1b4fd8; background: #1b4fd8; color: #fff; cursor: pointer;
  transition: transform var(--motion-press), background-color var(--motion-move);
}
@media (hover: hover) { #bell:hover { background: #1742b5; } }
#bell:active { transform: scale(.97); }
#bell:focus-visible { outline: 3px solid #1b4fd8; outline-offset: 2px; }
.dot { display: inline-block; inline-size: .5rem; block-size: .5rem; margin-inline-start: .4rem; border-radius: 50%; background: #ffd166; vertical-align: middle; transition: scale var(--motion-move); }
#bell[aria-expanded="true"] .dot { scale: 1.7; }

.widget { position: relative; display: inline-block; }
.panel {
  position: absolute; z-index: 1; inset-block-start: calc(100% + .5rem); inset-inline-start: 0;
  margin: 0; padding: 1rem; inline-size: min(22rem, calc(100vw - 2rem));
  border: 1px solid #77839a; border-radius: .75rem; background: #fff; color: inherit;
  box-shadow: 0 12px 32px rgb(22 32 44 / .18);
  transform-origin: 1.5rem 0; /* grows out of the bell, not out of the viewport centre */
  display: none; opacity: 0; transform: translateY(-8px) scale(.96);
  transition: opacity var(--motion-enter), transform var(--motion-enter), display var(--motion-enter) allow-discrete;
}
.panel[data-open] { display: block; opacity: 1; transform: none; }
@starting-style { .panel[data-open] { opacity: 0; transform: translateY(-8px) scale(.96); } }
.panel:not([data-open]) {
  transition: opacity var(--motion-exit), transform var(--motion-exit), display var(--motion-exit) allow-discrete;
}
.panel h2 { font-size: 1.05rem; margin: 0 0 .35rem; }
.panel ul { margin: 0; padding-inline-start: 1.2rem; }

@media (prefers-reduced-motion: reduce) {
  :root { --motion-press: 1ms linear; --motion-enter: 80ms linear; --motion-exit: 60ms linear; --motion-move: 1ms linear; }
  #bell:active { transform: none; }
  .panel, .panel[data-open], .dot, #bell[aria-expanded="true"] .dot { transform: none; scale: 1; }
  @starting-style { .panel[data-open] { transform: none; } }
}
```

`index.html`: click the bell, then click again while the panel is still moving — the transition reverses from its current position instead of snapping.

```html
<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Interface motion: specimen</title>
<link rel="stylesheet" href="motion.css">
</head>
<body>
<main>
  <h1>Notifications</h1>
  <p>Click the bell, then click it again mid-animation: the panel reverses from where it is instead of snapping.</p>
  <div class="widget">
    <button type="button" id="bell" aria-expanded="false" aria-controls="panel">Bell <span class="dot" aria-hidden="true"></span></button>

    <div id="panel" class="panel" role="region" aria-label="Notifications">
      <h2>3 new alerts</h2>
      <ul>
        <li>Saved search "Invoices Q3" matched 4 new items.</li>
        <li>Weekly digest is ready.</li>
        <li>Export finished.</li>
      </ul>
    </div>
  </div>
  <p id="status" role="status"></p>
</main>
<script>
  const bell = document.querySelector("#bell");
  const panel = document.querySelector("#panel");
  const status = document.querySelector("#status");

  bell.addEventListener("click", () => {
    const open = !panel.hasAttribute("data-open");
    panel.toggleAttribute("data-open", open);
    bell.setAttribute("aria-expanded", String(open));
    status.textContent = open ? "Notifications opened." : "Notifications closed.";
  });
</script>
</body>
</html>
```

## Step-by-Step
1. List every animation in the interface and write one sentence for what each explains; remove the rest.
2. Fill `motion_tokens.txt` and run `motion_audit.py`; fix every problem before writing component CSS.
3. Paste the printed `--motion-*` properties into the stylesheet and use them by role, never ad hoc ms values.
4. Anchor transforms with `transform-origin`; keep press feedback on `:active`, hover inside `@media (hover: hover)`, and focus-visible always visible.
5. Build opens and closes as transitions on `transform` and `opacity` with `allow-discrete` and `@starting-style`; verify that a second click mid-flight reverses smoothly.
6. Add the `prefers-reduced-motion: reduce` block and confirm that state changes still read without transform or scale.
7. Record a short clip at normal and slow speed, count dropped frames if motion stutters, and test on a mid-range phone.

## Validation
- `motion_audit.py` prints the four `--motion-*` declarations and `Motion tokens OK`, and flags a role out of range, a `linear` state transition, a malformed curve or a slower exit.
- The stylesheet contains exactly the printed token declarations and uses them through `var(--motion-*)`; no raw millisecond values remain in transition rules outside the reduced-motion block.
- In the specimen, clicking the bell twice quickly leaves the panel closed with `aria-expanded="false"` and no snap; the panel grows from `transform-origin: 1.5rem 0` next to the bell, not from the viewport centre.
- With reduced motion emulated, `transform` is `none`, durations are 100 ms or less and the open state is still visible and announced.
- This is a browser specimen and token audit, not a frame-by-frame performance profile or a WCAG conformance claim.

## Troubleshooting
- The panel snaps to the start when clicked mid-flight: a script restarts keyframes from zero; drive the change with a CSS transition on the target state or continue from `getAnimations()`.
- Opening looks smooth but closing freezes: add `transition-behavior: allow-discrete` for `overlay` and `display`, and give the closed state its own exit transition.
- The panel scales from its own centre or lands away from the trigger: set `transform-origin` to the anchor point and position it against a `position: relative` wrapper (`inset-block-start: calc(100% + .5rem)`, `inset-inline-start: 0`).
- Animations feel sluggish: lower durations to the ranges above, shorten exits and remove any animation that does not explain a change.
- Users report dizziness: the reduced-motion block disables transforms and loops but keeps a short fade; test with the OS setting and with browser emulation.
- Press feedback only appears with a mouse: make sure `:active` and `:focus-visible` styles exist outside `@media (hover: hover)`.

## Primary Sources
- [MDN: transition](https://developer.mozilla.org/en-US/docs/Web/CSS/transition) · [transition-behavior](https://developer.mozilla.org/en-US/docs/Web/CSS/transition-behavior) · [@starting-style](https://developer.mozilla.org/en-US/docs/Web/CSS/@starting-style)
- [MDN: transform-origin](https://developer.mozilla.org/en-US/docs/Web/CSS/transform-origin) · [prefers-reduced-motion](https://developer.mozilla.org/en-US/docs/Web/CSS/Reference/At-rules/@media/prefers-reduced-motion)
- [MDN: Popover API](https://developer.mozilla.org/en-US/docs/Web/API/Popover_API) · [Element.getAnimations()](https://developer.mozilla.org/en-US/docs/Web/API/Element/getAnimations)
- [W3C/WAI: Animation from Interactions (SC 2.3.3)](https://www.w3.org/WAI/WCAG22/Understanding/animation-from-interactions.html) · [Pause, Stop, Hide (SC 2.2.2)](https://www.w3.org/WAI/WCAG22/Understanding/pause-stop-hide.html)
