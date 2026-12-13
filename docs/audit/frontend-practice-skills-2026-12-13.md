# Frontend skills: parallel audit of runnable examples

December 13, 2026 UTC. Both language editions were read and updated.
Tests use the actual examples from the skill text, synthetic data and
local ports. An executed fixture is not a performance benchmark or a
certificate for an application built with the same framework.

| Skill | Reproduced result and main correction | Limits |
| --- | --- | --- |
| Modern CSS | In Chromium, two placements of the same component responded to their container rather than just the viewport. Both language samples stayed inside 320 px and kept a visible Tab outline; the old fixed grid minimum could overflow. | No manual assistive technology or other engines. |
| Tailwind v4 | Tailwind CSS 4.3.5 built both samples, generated the registered container-query selectors and custom theme color, and excluded an unregistered class. Chromium confirmed the column counts and focus. Replaced misleading class comments and invalid v3 spellings. | No production migration from v3, Vite/PostCSS or cross-browser certification. |
| Angular | Angular 22.3.3 built both exact localized examples with CLI production AOT; Chromium confirmed filter, completion, count and preserved checked state. Removed broken imports and unsupported advice about effects. | SSR, authentication or deployment. |
| Vue | Vue 3.5.47 and Vite 8.4.2 compiled both SFC examples. Browser tests kept item state when filtered and restored. Replaced disconnected props and state fragments with a complete component. | Routing, API integration or production. |
| Svelte | Svelte 5.61.0 and Vite compiled both versions; Chromium checked selection, count and empty state. Removed obsolete scaffold instruction and the inaccurate claim of no runtime. | SSR, authentication or deployment. |
| Astro | Astro 7.5.1/Node 24.24.0 built both exact examples: Markdown rendered to HTML without client scripts; missing title failed schema. Removed older content collection shape. | Browser hydration, SSR or deployment. |
| Bun Runtime | Bun 1.4.5 ran both exact SQLite examples: round-trip of a literal apostrophe, rejection of a failed constraint and unchanged output. Removed unsupported runtime equivalence and speed claims. | Concurrent/persistent production workloads and Node compatibility generally. |
| Next.js | Next 16.5.1 with React 19.3.1 built in production mode on Node 24. The page rendered its title and heading; the route returned checked JSON for 200/400/404. Corrected the module mode required by the sample. | Hosted deployment, browser cache or load. |
| TypeScript | TypeScript 7.0.2 emitted and ran the valid program, rejected five invalid runtime values, and failed to compile a wrong static type. | Incremental migration of existing projects. |
| React 19 | React 19.3.1/Vite 8.4.2 built the exact example; Chromium confirmed invalid input, pending, success and reset. | Production hosting, performance or an accessibility audit. |

The site also had a separate, verified frontend bug: blocking browser
storage left the language switch stuck after switching to Russian. It
now uses the browser locale as a fallback, tracks the in-page selection,
and ignores invalid persisted locale values. The responsive test
replays both directions on a 320 px guide page with storage blocked.
This does not change the language of the authored guide text.

Primary references are linked from the skills; CSS references include
[CSS container size queries](https://drafts.csswg.org/css-conditional-5/#size-container),
[Tailwind CLI](https://tailwindcss.com/docs/installation/tailwind-cli),
[theme variables](https://tailwindcss.com/docs/theme), and
[class detection](https://tailwindcss.com/docs/detecting-classes-in-source-files).

Replay the exact sources with `tests/test_css_tailwind_skill_examples.py`,
`tests/test_frontend_framework_skill_browser.py`,
`tests/test_astro_bun_skill_examples.py`, and
`tests/test_frontend_react_next_typescript_skill_examples.py`. Each test
documents the relevant opt-in runtime settings.
