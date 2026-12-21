---
name: plain-language
description: "Edit procedures and product copy into plain language with a deterministic linter for sentence length, passive voice, nominalizations, vague words and ambiguous requirements."
category: communications
tags: [plain-language, writing, editing, communications, style, linter, technical-writing]
models: [sonnet, opus, gpt-6, gemini-3, glm-5]
version: 1.0.0
created: 2026-12-21
updated: 2026-12-21
author: ssrjkk
---

# Plain Language

> A reader who has to read a sentence twice was failed by the writer, not by the reader.

## Quick Start
1. Save the text as `before.txt` and run the linter from Examples; fix one rule at a time from the top of the file.
2. Split long sentences, name the actor in passive ones, turn nominalizations back into verbs and replace vague words with the exact choice.
3. Re-run until the linter prints `Plain language OK`, then read the result aloud and restore any fact the edit dropped.

## When to Use
- When editing procedures, release notes, UI microcopy, onboarding help, error messages or support macros that people follow under time pressure.
- When documentation grew long sentences, passive constructions and words like "appropriate" or "as needed" that hide the decision.
- When a text must be translated: short controlled sentences lower cost and ambiguity for translators and localizers.
- For tone and voice edits use `communications/humanize-copy-pro`; for evidence-focused rewriting of RFCs and release notes use `communications/no-slop-writing`.

## Best Practices
- **One idea per sentence.** Procedures: at most 20 words. Descriptions: at most 25. Split at "and", "which" or "because" instead of piling up commas.
- **Name the actor and use the active voice.** "The editor deletes drafts after 30 days", not "Drafts are deleted after 30 days". Passive is acceptable only when the actor is genuinely unknown or irrelevant, and the linter output is a prompt to check, not a verdict.
- **Use verbs, not nominalizations.** "Decide", "export", "install" instead of "make a decision", "perform an export", "carry out an installation".
- **One word for one thing.** Pick "select" or "choose" and keep it for the whole text; define a product term once and reuse it exactly.
- **Be exact instead of polite-vague.** Replace "appropriate", "relevant", "various", "properly", "as needed", "etc." with the specific option, limit or list.
- **Say what kind of requirement it is.** "Must" for a requirement, "can" for a capability, imperative for a step ("Press Save."). Avoid "should", which leaves the reader unsure whether the step is mandatory.
- **Structure procedures.** Start with the goal, put prerequisites before the first step, use a numbered list with one action per item, and put warnings before the action they protect.
- **Keep facts, terms and safety warnings intact.** Simplifying never means dropping a limit, a unit, a warning or a legally required phrase; keep numbers, units and dates in one consistent format.
- **Read the result aloud.** The linter catches patterns, not meaning: verify that the edited text still says the same thing and that a new reader can follow it.

## Dependencies
Python 3.10+ and no packages for the linter. No other tools are required.

## Examples

A first draft with typical problems (`before.txt`):

```text
# Delete a workspace

A workspace can be deleted by an administrator after all projects in it are archived, and the action cannot be undone.

Before you start, make a selection of the workspace and perform an export of its projects, because the data should be kept until the deletion is complete.

Choose the appropriate option in the dialog and repeat the process for the various archived projects as needed.

Select Delete, confirm the workspace name, and wait for the confirmation email.
```

The linter: exit code 1 lists every finding with its sentence number and rule; a clean text prints `Plain language OK`.

```python
from pathlib import Path
import re
import sys

MAX_WORDS = 25
WORD = re.compile(r"[A-Za-z0-9][A-Za-z0-9'’-]*")
PASSIVE = re.compile(
    r"\b(?:is|are|was|were|be|been|being)\s+(?:\w+ed|written|shown|done|made|given|taken|sent|kept|set|put|held|run|built|found|known|read)\b",
    re.I,
)
NOMINAL = re.compile(
    r"\b(?:make|makes|made|making|perform|performs|performed|provide|provides|provided|carry out|carries out|conduct|conducts|give|gives|take|takes)"
    r"\s+(?:a|an|the)\s+\w+(?:tion|sion|ment|ance|ence)\b",
    re.I,
)
VAGUE = re.compile(r"\b(?:etc\.?|and so on|as needed|appropriate|appropriately|relevant|various|properly|accordingly)\b", re.I)
SHOULD = re.compile(r"\bshould\b", re.I)


def sentences(text: str) -> list[str]:
    result: list[str] = []
    for line in text.splitlines():
        clean = line.lstrip("# ").strip()
        if clean:
            result.extend(part.strip() for part in re.split(r"(?<=[.!?])\s+", clean) if part.strip())
    return result


def lint(text: str, max_words: int = MAX_WORDS) -> list[str]:
    issues: list[str] = []
    for number, sentence in enumerate(sentences(text), 1):
        count = len(WORD.findall(sentence))
        short = sentence if len(sentence) <= 70 else sentence[:67] + "..."
        if count > max_words:
            issues.append(f"{number}: sentence-length {count} words (max {max_words}): {short}")
        if PASSIVE.search(sentence):
            issues.append(f"{number}: passive-voice: {short}")
        if NOMINAL.search(sentence):
            issues.append(f"{number}: nominalization: {short}")
        if VAGUE.search(sentence):
            issues.append(f"{number}: vague-word: {short}")
        if SHOULD.search(sentence):
            issues.append(f"{number}: ambiguous-should: {short}")
    return issues


if __name__ == "__main__":
    text = Path(sys.argv[1]).read_text(encoding="utf-8")
    issues = lint(text)
    print("\n".join(issues) if issues else "Plain language OK")
    raise SystemExit(1 if issues else 0)
```

The edited draft (`after.txt`) passes the linter and keeps every fact:

```text
# Delete a workspace

An administrator can delete a workspace after the team archives its projects. The deletion removes the projects and their history permanently.

Before you start, export the projects you want to keep. Keep the export until the deletion is complete.

Open the workspace menu and select Delete. Confirm the workspace name and wait for the confirmation email.
```

What each rule means in practice:

```text
sentence-length   over 25 words: split at "and", "which" or "because"; procedures aim for 20
passive-voice     "is/are/was/were/be/been/being + -ed": name the actor and use the active verb
nominalization    "make a selection", "perform an export": use the verb ("select", "export")
vague-word        "appropriate", "various", "as needed", "etc.": write the exact option or limit
ambiguous-should  "should": write "must" for a requirement, "can" for a capability, or an imperative
The linter is a first pass for patterns, not a judge of meaning: keep product terms, warnings and facts.
```

## Step-by-Step
1. Identify the reader, the task and the consequence of getting it wrong; keep warnings and required terms in a list before editing.
2. Run the linter on the draft and fix findings from the first sentence to the last, one rule at a time.
3. Rewrite passive sentences: ask "who does this?"; if the answer matters, make it the subject; if not, allow the exception.
4. Replace nominalizations with verbs and vague words with the exact option, number or list.
5. Check procedures for structure: goal first, prerequisites before the first step, one action per numbered item, warnings before the action they protect.
6. Read the result aloud and compare it with the protected list: no fact, unit, warning or legal phrase was lost.
7. Save the pair `before.txt` and `after.txt` in the change so reviewers can see what changed and why.

## Validation
- The linter exits 1 on the first draft and reports `sentence-length`, `passive-voice`, `nominalization`, `ambiguous-should` and `vague-word`; it exits 0 with `Plain language OK` on the edited draft.
- `lint()` accepts a custom `max_words` for teams that enforce the stricter 20-word procedure limit, and no sentence in the edited draft exceeds 25 words.
- A read-aloud pass confirms that the edited text keeps every fact, number, warning and defined term from the protected list.
- The linter is a deterministic pattern check, not an accessibility or readability certification; it cannot judge whether the text is true or complete.

## Troubleshooting
- A required product term triggers `vague-word` or `nominalization`: keep the term, add the line to an allowlist in your copy of the regex, and document why; never weaken the rule for everything else.
- The passive flag fires on an adjective ("the form is completed"): treat linter output as a review prompt, not a mandate, and leave genuine exceptions with a comment.
- The edit reads like a telegram: keep articles and connectors the reader needs; plain does not mean clipped.
- A procedure still fails after shortening: check that each numbered step has exactly one action and that prerequisites are not buried in the middle.
- Translations complain about ambiguity: fix the source, not the translation — one word per concept and explicit "must"/"can" wording.

## Primary Sources
- [ASD-STE100 Simplified Technical English](https://www.asd-ste100.org/) · [Write plain language (GOV.UK)](https://www.gov.uk/guidance/content-design/writing-for-gov-uk)
- [plainlanguage.gov: guidelines and checklists](https://www.plainlanguage.gov/guidelines/) · [Federal Plain Language Guidelines](https://www.plainlanguage.gov/guidelines/)
- [W3C/WAI: Writing for Web Accessibility](https://www.w3.org/WAI/tips/writing/) · [Microsoft Writing Style Guide](https://learn.microsoft.com/en-us/style-guide/welcome/)
