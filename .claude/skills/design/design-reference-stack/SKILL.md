---
name: design-reference-stack
description: "Route design work through reference galleries and external agent skills: what to borrow, what to replace, and which checker to run before calling the interface done."
category: design
tags: [design, references, galleries, anti-slop, art-direction, routing, ui, checklists]
models: [sonnet, opus, gpt-6, gemini-3, glm-5]
version: 1.0.0
created: 2026-12-21
updated: 2026-12-21
author: ssrjkk
---

# Reference Routing for Design Work

> Galleries lend structure and mood; authorship comes from what you deliberately break.

## Quick Start
1. Classify the task: landing or SaaS page, product UI, AI generation, final polish or the mandatory anti-AI-slop pass.
2. Open only the sources from the routing table, one or two at a time, and write a take list: what to borrow (structure or behaviour only), what never to copy, what you add yourself.
3. Build, make one deliberate mutation per borrow, add the mandatory own elements, then run the checkers listed for the route and record the ledger.

## When to Use
- When a page or interface needs a direction and you want reference sources with explicit rules of use instead of unlimited inspiration.
- When a generator produced a first draft and you need to make it yours before calling it done.
- When you need to choose between several external design skills, linters and reviewers without stacking all of them.
- Not for pure implementation work with no visual decision. For a launch film or motion piece start with `media/cinetic-studio`; for a handoff document use `design/design-spec-md`.

## Best Practices

### Galleries: what to borrow, what to replace, what to add

| Gallery | Borrow only | Never copy | Mandatory own addition |
| --- | --- | --- | --- |
| [motionsites.ai](https://motionsites.ai/) | Structure and mood of a motion or 3D landing | The AI prompt wholesale; the generated page as the result | Break the composition by hand after generation |
| [navbar.gallery](https://www.navbar.gallery/) | Behaviour of real navigation: states, menus, scroll response | Visual appearance | Restyle completely and add one micro-element of your own |
| [footer.design](https://www.footer.design/) | Footer structure | Any visual design | One brand element is mandatory |
| [cta.gallery](https://www.cta.gallery/) | The principle behind a call to action | The button or block itself | Change shape, weight, hover behaviour and copy completely |
| [404s.design](https://404s.design/) | The idea (low priority) | The execution | Own, useful execution in the brand language: real recovery links, search, status |
| [unsection.com](https://www.unsection.com/) | Layout only — the most dangerous source | Copy, visuals, tokens, icons, everything else | Replace everything and add own blocks |
| [bentogrids.com](https://bentogrids.com/) | The principle of tiles with different sizes | The rhythm of the grid | Change the rhythm and add an anchor tile |
| [60fps.design](https://60fps.design/) | The feeling of a real micro-animation | The animation itself | Change timing and easing, and add your own micro-interactions |

### Route by task

| Task | Open first | Then run |
| --- | --- | --- |
| Landing page / SaaS | navbar.gallery, cta.gallery, unsection.com | Taste Skill, then `design-taste-direction` and Impeccable |
| Product UI | 60fps.design | Emil Kowalski Skills and Make Interfaces Feel Better, then Vercel Web Design Guidelines |
| AI generation | motionsites.ai | Taste Skill with mixing and overrides (never the first output), break the composition by hand, then Impeccable |
| Final polish | — | Make Interfaces Feel Better and Emil Kowalski Skills, then Vercel Web Design Guidelines |
| Anti-AI-slop (always before ship) | — | Impeccable as filter and reviewer, plus one measurable check from Hard gates |

### Core five

| Skill | What it gives | How to use it |
| --- | --- | --- |
| [Impeccable](https://github.com/pbakaus/impeccable) | 60+ checks for typical AI mistakes, `/critique`, `/polish` and related commands | As a filter and reviewer, not as a style generator |
| [Taste Skill](https://github.com/Leonxlnx/taste-skill) | Art direction, colours, fonts, real photos and a browser check | Strong for landings; mix outputs and override for the brand, never accept the first result |
| [Emil Kowalski Skills](https://github.com/emilkowalski/skills) | Motion, easing, `transform-origin`, interruptible animations, interaction details | Take the principles, do not copy the specific animations |
| [Make Interfaces Feel Better](https://github.com/jakubkrehel/make-interfaces-feel-better) | 19 polish principles: concentric radius, optical alignment, shadows, hit areas, tabular numbers | The final layer that makes an interface feel premium |
| [Vercel Web Design Guidelines](https://github.com/vercel-labs/agent-skills) | 100+ audit rules for accessibility, focus, forms, motion and performance | The last audit before release; skill folder `web-design-guidelines` |

### Broader set: pick by discipline

| Skill | What it gives | Take it when |
| --- | --- | --- |
| [UI UX Pro Max](https://github.com/nextlevelbuilder/ui-ux-pro-max-skill) | Searchable base of styles, palettes, font pairings and UX rules | Direction is needed fast |
| [Hallmark](https://github.com/Nutlope/hallmark) | Anti-slop skill for landing and marketing pages with themes and a render check | The page must stop looking AI-generated |
| [jakubkrehel/skills](https://github.com/jakubkrehel/skills) | better-ui, better-typography, better-colors, better-layout, better-accessibility, better-writing and review | A wider polish pass across disciplines |
| [frontend-agent-skills](https://github.com/hueyexe/frontend-agent-skills) | Nine skills: visual composition, design systems, forms, accessibility, UX writing, interaction patterns | Thinking in systems rather than in one hero section |
| [wondelai/skills](https://github.com/wondelai/skills) | Refactoring UI, Web Typography (Jason Santa Maria), UX Heuristics (Nielsen and Krug), ios-hig-design for native iOS | Improving an existing UI, typography or usability audit |
| [ibelick/skills](https://github.com/ibelick/skills) | baseline-ui, fixing-motion-performance, create-design-md, improve-ui, extract-taste (`ibelick/ui-skills` is the CLI and site) | Documenting a system or extracting taste from a live site |
| [taylorwinfield/ux-ui-skills](https://github.com/taylorwinfield/ux-ui-skills) | Ten skills: grounding, designing states not screens, visual hierarchy, interaction craft, anti-slop audit | The agent starts inventing tokens or forgetting states |
| [Ochrelle](https://github.com/izynu/ochrelle) | One master and 27 style specialists with WCAG guardrails | A pronounced art direction is required |

### Hard gates: what checks the result instead of advising

| Skill | What it measures | Take it when |
| --- | --- | --- |
| [ux-ui-agent-skills](https://github.com/plugin87/ux-ui-agent-skills) | 52 objective gates (many open a real browser), DTCG tokens, WCAG 2.2 AA to AAA, 26 skills | Design-system code must prove itself before merge |
| [accessibility-agents](https://github.com/Community-Access/accessibility-agents) | WCAG 2.2 AA review, an edit gate for user-facing files, scanners | Accessibility must be an enforced process |
| [unslop](https://github.com/avivgerz-hue/unslop) | UI linter: 72 rules, a grade, a refactor plan, CLI, MCP server and skill | You need a before/after number for UI quality |
| [color-expert](https://github.com/meodai/skill.color-expert) | Colour science: colour spaces, APCA and WCAG, palettes, pigment mixing | Palettes, contrast and dark mode (CC-BY-4.0) |
| [dejank](https://github.com/gbasin/dejank) | React visual jank: 18 anti-patterns plus Playwright and DevTools workflows | Something flickers, shifts or flashes |
| [tinte](https://github.com/Railly/tinte) · [extract-design-system](https://github.com/arvindrk/extract-design-system) | Compile a design system into an agent plugin with token lint; extract tokens from a public site | Your own design system or a taste extraction from a reference |

### Motion, 3D and process

| Skill | What it gives | Take it when |
| --- | --- | --- |
| [motion-skills](https://github.com/iart-ai/motion-skills) · [motion-design-skills](https://github.com/iart-ai/motion-design-skills) | 56 motion and animation skills in 19 packs; motion fundamentals and engines | Kinetic type, data-viz, Reels, WebGL, Manim |
| [claude-remotion-skill](https://github.com/haidrrrry/claude-remotion-skill) | Remotion motion graphics and video editing | Existing Remotion projects |
| [video-shotcraft](https://github.com/Vincentwei1021/video-shotcraft) · [open-3d-skills](https://github.com/Moh4696/open-3d-skills) · [explainer-video](https://github.com/doorlessai/explainer-video) | Remotion shot recipes and previews; 3D and scroll scenes with 60 fps capture; deterministic Three.js explainer templates | Product promos, 3D landing scenes, explainers |
| [gstack](https://github.com/garrytan/gstack) · [ponytail](https://github.com/DietrichGebert/ponytail) · [planning-with-files](https://github.com/OthmanAdi/planning-with-files) | Review with evidence and a destructive-command guard; anti-overengineering; plan files against context drift | The process around the interface, not the pixels |

### Minimal working set 2026

1. States: [ui-states](https://github.com/mrigankad/ui-states) or `ux-states-audit` inside [meridian](https://github.com/markmdev/meridian) — loading, empty, error, offline and long-content states.
2. Forms: `building-forms` inside [ai-design-components](https://github.com/ancoleman/ai-design-components) — validation, WCAG, wizards.
3. Typography: `better-typography` in [jakubkrehel/skills](https://github.com/jakubkrehel/skills) or `typography-scale-builder` in [OneWave-AI/claude-skills](https://github.com/OneWave-AI/claude-skills).
4. Components: the `shadcn` skill inside [shadcn-ui/ui](https://github.com/shadcn-ui/ui) or [design-systems-to-agent-skills](https://github.com/vercel-labs/design-systems-to-agent-skills) for your own system.
5. Final filter: Impeccable or Vercel Web Design Guidelines — the last check, not the first idea.

### Rules of use

- Take structure and mood, never text, CSS, images, icons or whole prompts; a gallery is a source of patterns, not of assets.
- After any generation, break the composition by hand: change the grid rhythm, section order, type scale or motion timing.
- Every borrow gets a ledger line: source, what was borrowed, what was replaced, which own element and which checkers ran.
- External skills are references, not bundled dependencies. Their licences and quality belong to their authors; verify the repository before installing anything.
- Run at most one generator and one reviewer per stage; stacking five skills produces noise, not taste.

## Step-by-Step
1. Classify the task and pick a single route row; open at most two galleries and note their URLs and the access date.
2. Write the reference brief from Examples: borrow, replace, own additions, checkers.
3. Translate each borrow into a structural or behavioural decision, then mutate it (for example, turn a bento rhythm into an asymmetric grid with one anchor tile).
4. Add the mandatory own elements: a navbar micro-element, a brand element in the footer, own blocks beyond the borrowed layout, an anchor tile, own micro-interactions.
5. Replace all original copy, media and tokens; if a leftover is recognisable from the source, remove it.
6. Run the route checkers in order: anti-slop filter, polish layer, then the measurable gate; log command outputs, not impressions.
7. Check the rendered page at 320 px and desktop width, with keyboard focus visible and reduced motion respected.
8. Record the ledger and unresolved gaps; ship only when the ledger is complete.

## Examples

Reference brief (fill it before opening a code editor):

```text
task: landing / SaaS
borrow:
  - navbar.gallery -> mobile drawer closes on route change, focus returns to the trigger
  - bentogrids.com -> unequal tile sizes for feature proof
replace: all colours, logo, type scale, illustrations, copy, CTA wording
own:
  - navbar: scroll-progress hairline under the header
  - bento: anchor tile with the live product metric
  - cta: two-step action with an inline confirmation state
checkers: impeccable /critique, unslop, vercel web-design-guidelines
evidence: 320 px and 1440 px renders, keyboard pass, known gaps
```

Ledger file `ledger.txt` for the checker below:

```text
borrow: navbar.gallery -> drawer behaviour; bentogrids.com -> unequal tile sizes
replace: colours, logo, type scale, illustrations, copy, CTA wording
own: scroll-progress hairline; anchor tile with the live metric; two-step CTA
checkers: impeccable /critique; unslop; vercel web-design-guidelines; 320/1440 renders
```

A dependency-free check that the ledger is complete before review:

```python
from pathlib import Path
import sys

REQUIRED = ("borrow", "replace", "own", "checkers")


def check_ledger(path: Path) -> list[str]:
    problems = []
    lines = path.read_text(encoding="utf-8").splitlines()
    for field in REQUIRED:
        value = next((line.split(":", 1)[1].strip() for line in lines if line.strip().lower().startswith(field + ":")), "")
        if not value:
            problems.append(f"missing or empty: {field}")
    return problems


if __name__ == "__main__":
    issues = check_ledger(Path(sys.argv[1]))
    print("\n".join(issues) if issues else "Ledger OK")
    raise SystemExit(1 if issues else 0)
```

A compact route record when several pages are produced in one project:

```json
{
  "task": "landing-saas",
  "galleries": ["navbar.gallery", "cta.gallery", "unsection.com"],
  "mutations": ["unsection layout -> split hero with proof in the first screen"],
  "own_elements": ["scroll-progress hairline", "anchor bento tile", "two-step CTA"],
  "checkers": ["impeccable", "unslop", "vercel-web-design-guidelines"],
  "verified": "2026-12-21"
}
```

## Validation
- No original copy, images, icons, CSS, prompts or code from a gallery or an external skill remain in the result; every borrow is listed in the ledger.
- Each borrow has at least one structural mutation, and every mandatory own element from the gallery table is present.
- The ledger passes the check above, and the route checkers were actually run with their output saved; impressions do not count as evidence.
- The rendered page fits 320 px and desktop width without horizontal scrolling; keyboard focus is visible; contrast and motion preferences were checked.
- Every external link used in the work was opened on the day of use; unverified third-party skills are mentioned by name without a URL.
- Known gaps are written down explicitly instead of being hidden behind a confidence claim.

## Troubleshooting
- The result still looks like the reference: delete its most recognisable feature (hero layout, tile rhythm, CTA shape) and rebuild that part from the product's own content.
- Five skills disagree: keep one generator for the stage and one reviewer, and settle conflicts by the measurable gate, not by majority vote.
- A gallery or repository is unreachable or changed: note the access date and describe the pattern in words; do not paste archived screenshots into the project.
- The page passes the linter but feels flat: return to the gallery table and add one own micro-interaction or a stronger anchor element, then re-run the affected checks.
- A skill asks to be installed but you only need its ideas: read its public description, cite it in the ledger, and do not install anything you have not reviewed.

## Sources
Gallery and skill links were checked on 2026-12-21. The eight galleries: [motionsites.ai](https://motionsites.ai/), [navbar.gallery](https://www.navbar.gallery/), [footer.design](https://www.footer.design/), [cta.gallery](https://www.cta.gallery/), [404s.design](https://404s.design/), [unsection.com](https://www.unsection.com/), [bentogrids.com](https://bentogrids.com/), [60fps.design](https://60fps.design/). External skills are listed for orientation only and are not bundled with this library.
