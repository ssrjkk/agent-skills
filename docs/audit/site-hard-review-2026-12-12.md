# Site acceptance: reproduced defects, fixes and limits

Baseline: GitHub main `3281ebb`. Scope: shared documentation rendering, the catalog, and key navigation/clipboard behavior, not the technical review of every lesson.

| Defect | Evidence and correction |
| --- | --- |
| Notes rendered emphasis, inline code and source links as raw Markdown. | The published pytest lesson contained literal references rather than anchors. The renderer now formats the supported inline syntax, distinguishes prose from fences, keeps code literal, and renders ordered steps as lists. A fixture exercises formatting, literal code, and unsupported link targets. |
| Copy button claimed success when both clipboard routes failed. | Forced rejection of the modern Clipboard API and a false legacy return. The control now signals success only on an actual successful write. On failure, it announces the error and exposes the selected text in a dialog. |
| Keyboard navigation had conflicting interaction models. | The card link and copy control are separate. Sections use native buttons with pressed state instead of incomplete ARIA tabs; single-character global shortcuts are removed. Secondary pages bypass repeated navigation to their own main region. |
| The interface overstated evidence and omitted a prerequisite. | The score is identified as an automated structure check, not technical accuracy. The Install section links to setting up the SDK before running the skill command. |

References: [W3C on bypassing repeated blocks](https://www.w3.org/WAI/WCAG22/Understanding/bypass-blocks.html), [W3C on character shortcuts](https://www.w3.org/WAI/WCAG22/Understanding/character-key-shortcuts.html), [WHATWG on link content](https://html.spec.whatwg.org/multipage/text-level-semantics.html#the-a-element).

The site-wide build and catalog tests cover generated structure, routes and representative interactions. This is not a WCAG conformance claim, a live-service benchmark, or proof that the remaining material is technically current.
