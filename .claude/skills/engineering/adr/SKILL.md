---
name: adr
description: "Write and lint architecture decision records: numbered files, status lifecycle, supersession links, required sections and dates checked by a validator."
category: engineering
tags: [adr, architecture, documentation, decision-record, governance, engineering, lint]
models: [sonnet, opus, gpt-6, gemini-3, glm-5]
version: 1.0.0
created: 2026-12-21
updated: 2026-12-21
author: ssrjkk
---

# Architecture Decision Records

> Code shows what you built. The ADR explains why, what you traded away and what would make you change your mind.

## Quick Start
1. Create `adr/` in the repository and save the validator from Examples as `adr_lint.py`.
2. Copy the template: `NNNN-kebab-title.md` with a numbered `# NNNN Title`, `- Status:`, `- Date:` and four sections — Context, Decision, Consequences, Alternatives considered.
3. Run `python adr_lint.py adr`; fix every finding, then open the ADR as a pull request so the decision is reviewed like code.

## When to Use
- When the team makes a decision that is expensive to reverse: architecture style, database or queue choice, framework, auth model, data retention, build-versus-buy.
- When the same debate keeps returning because nobody remembers what was decided or why.
- When onboarding engineers or auditors ask "why is it built this way?".
- For the design itself use `engineering/clean-architecture`; for review practice see `engineering/code-review`.

## Best Practices
- **One decision per record.** If the title needs "and", split it. An ADR is one to two pages a future teammate can read in five minutes.
- **Write the four sections honestly.** Context: forces, constraints and numbers at the time. Decision: one sentence in the active voice ("We use…"). Consequences: what becomes easier and what becomes harder, including accepted costs. Alternatives considered: real options and why each lost — this is the section that stops relitigating.
- **Records are immutable.** Fix typos, but never rewrite an accepted decision. A changed decision is a new ADR that supersedes the old one; the old record gets `Status: superseded by NNNN` and the new one lists `- Supersedes: NNNN`.
- **Use the status lifecycle.** `proposed` while in review, then `accepted` or `rejected`; later `deprecated`, `amended by NNNN` or `superseded by NNNN`. The validator refuses a supersession where the two records disagree.
- **Number sequentially and never reuse.** Files are `NNNN-kebab-case.md`, numbers start at 0001 with no gaps, and a deleted ADR number is never handed out again. Renumbering a draft before merge is fine; after merge it is history.
- **Store records next to the code and review them in pull requests.** `adr/` or `docs/adr/` in the same repository; link the ADR number in the PR, commit message or code comment near the affected module.
- **Record the rejected options with their reasons.** "We chose X over Y because Z" is the expensive knowledge; without it the same discussion restarts in six months.
- **Do not over-document.** A linter or a variable rename needs no ADR. Choose the threshold (for example: affects more than one team, costs more than a sprint to reverse, or changes a public contract) and apply it consistently.
- **Lint the set in CI.** The validator checks numbering, titles, status, dates, required sections, empty sections and supersession links on every pull request.

## Dependencies
Python 3.10+ and no packages for the validator. No other tools are required.

## Examples

Record `0001`, the decision to keep ADRs at all (`adr/0001-record-architecture-decisions.md`):

```markdown
# 0001 Record architecture decisions

- Status: accepted
- Date: 2026-12-10

## Context
Architecture choices were discussed in chat and lost after a few months.

## Decision
We record every significant decision as a numbered ADR in `adr/`.

## Consequences
Decisions have an owner, a date and a status; changing one means superseding it.

## Alternatives considered
A wiki page: no review trail. Nothing: cheaper, but unsearchable.
```

Record `0002`, a later-accepted decision (`adr/0002-use-shared-postgres-cache.md`):

```markdown
# 0002 Use a shared Postgres cache for reporting

- Status: accepted
- Date: 2026-12-14

## Context
The reporting worker reads report results from a shared PostgreSQL cache table.

## Decision
Use a shared PostgreSQL table as the reporting cache.

## Consequences
Every report query pays a network hop; cache growth needs a cleanup job.

## Alternatives considered
SQLite: local, but harder to share between workers. No cache: simpler, slower.
```

Record `0004`, a draft that breaks four rules (`adr/0004-use-sqlite-for-local-cache.md`):

```markdown
# Use SQLite for the local cache

- Status: accepted
- Date: 2026-12-18
- Supersedes: 0002

## Context
The reporting worker needs a local, rebuildable cache; network hops to the shared cache dominate report time.

## Decision
Use SQLite files for the reporting cache and drop the shared PostgreSQL cache.

## Consequences
The cache is disposable and local; each worker rebuilds its own copy.
```

The validator, `adr_lint.py`: exit code 1 lists every finding; a clean directory prints `ADRs OK`.

```python
from pathlib import Path
import re
import sys

NAME = re.compile(r"^(\d{4})-[a-z0-9]+(?:-[a-z0-9]+)*\.md$")
STATUS = re.compile(r"^(proposed|accepted|rejected|deprecated|superseded by \d{4}|amended by \d{4})$")
DATE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
SECTIONS = ("Context", "Decision", "Consequences", "Alternatives considered")


def parse(path: Path) -> dict:
    lines = path.read_text(encoding="utf-8").splitlines()
    title = next((line[2:].strip() for line in lines if line.startswith("# ")), "")
    meta: dict[str, str] = {}
    sections: dict[str, list[str]] = {}
    current: str | None = None
    for line in lines:
        meta_match = re.match(r"^- ([A-Za-z ]+):\s*(.*)$", line)
        if meta_match:
            meta[meta_match[1].strip().lower()] = meta_match[2].strip()
        elif line.startswith("## "):
            current = line[3:].strip()
            sections[current] = []
        elif current is not None:
            sections[current].append(line.strip())
    return {"title": title, "meta": meta, "sections": sections}


def lint(folder: Path) -> list[str]:
    problems: list[str] = []
    records: dict[str, dict] = {}
    for path in sorted(folder.iterdir()):
        if not path.is_file() or path.suffix != ".md":
            continue
        match = NAME.fullmatch(path.name)
        if not match:
            if path.name[:1].isdigit():
                problems.append(f"{path.name}: filename: use NNNN-kebab-case.md")
            continue
        number = match[1]
        record = parse(path)
        records[number] = record
        if not record["title"].startswith(f"{number} "):
            problems.append(f'{number}: title: heading must start with "{number} "')
        status = record["meta"].get("status", "")
        if not STATUS.fullmatch(status):
            problems.append(f"{number}: status: invalid or missing Status ({status or 'empty'})")
        if not DATE.fullmatch(record["meta"].get("date", "")):
            problems.append(f"{number}: date: use YYYY-MM-DD")
        for section in SECTIONS:
            if section not in record["sections"]:
                problems.append(f"{number}: missing-section ## {section}")
            elif not any(line for line in record["sections"][section]):
                problems.append(f"{number}: empty-section ## {section}")
    expected = 1
    for number in sorted(records):
        while expected < int(number):
            problems.append(f"sequence: missing ADR {expected:04d}")
            expected += 1
        expected = int(number) + 1
    for number, record in sorted(records.items()):
        superseded = record["meta"].get("supersedes", "")
        for target in (part.strip() for part in superseded.split(",") if part.strip()):
            other = records.get(target)
            if other is None:
                problems.append(f"{number}: supersession: supersedes missing ADR {target}")
            elif other["meta"].get("status") != f"superseded by {number}":
                problems.append(f'{number}: supersession: supersedes {target}, so {target} status must be "superseded by {number}"')
        status = record["meta"].get("status", "")
        if status.startswith("superseded by "):
            newer = status.removeprefix("superseded by ")
            other = records.get(newer)
            listed = [part.strip() for part in other["meta"].get("supersedes", "").split(",")] if other else []
            if other is None or int(newer) <= int(number) or number not in listed:
                problems.append(f"{number}: supersession: status says superseded by {newer}, but {newer} does not supersede it")
    return problems


if __name__ == "__main__":
    problems = lint(Path(sys.argv[1]))
    print("\n".join(problems) if problems else "ADRs OK")
    raise SystemExit(1 if problems else 0)
```

What the validator prints for the three files above, and the fixes that make the set pass:

```text
0004: title: heading must start with "0004 "
0004: missing-section ## Alternatives considered
sequence: missing ADR 0003
0004: supersession: supersedes 0002, so 0002 status must be "superseded by 0004"

Fix: rename the file to 0003-use-sqlite-for-local-cache.md, start the heading with "# 0003 ",
add "## Alternatives considered" with at least one line, and set 0002 Status to "superseded by 0003".
Second run: ADRs OK
```

## Step-by-Step
1. Check that the decision meets your ADR threshold; if not, write a comment in the pull request instead.
2. Pick the next free number; never reuse a merged one. Create `adr/NNNN-kebab-title.md` from the template.
3. Write the Context with the constraints and numbers as they are today, not the solution in disguise.
4. Write the Decision in one active sentence; add the key implementation details the team must follow.
5. List Consequences: gains, costs, risks and follow-up work; then Alternatives considered with the reason each lost.
6. Set `- Status: proposed`, open a pull request and move it to `accepted` or `rejected` after review.
7. When a later decision replaces this one, write a new ADR with `- Supersedes: NNNN` and update the old record to `superseded by NNNN` in the same change.
8. Run `python adr_lint.py adr` in CI so numbering, sections and supersession links stay consistent.

## Validation
- `python adr_lint.py adr` exits 1 on the draft set with four findings: the `0004` title prefix, the missing `Alternatives considered` section, the missing ADR `0003` in the sequence and the supersession mismatch with `0002`.
- After the listed fixes the same command exits 0 and prints `ADRs OK`; every superseded record points to an existing newer ADR that lists it under `- Supersedes:`.
- Filenames match `NNNN-kebab-case.md`, numbers start at `0001` without gaps, statuses are from the allowed set and dates are ISO `YYYY-MM-DD`.
- The validator checks form and cross-references, not writing quality: a reviewer still has to confirm that the context is honest and the alternatives are real.

## Troubleshooting
- An accepted ADR contains a mistake: fix typos in place; for a changed decision, write a new ADR that supersedes the old one instead of editing history.
- The sequence check fails after deleting a draft: renumber unmerged drafts, or leave a tombstone ADR with `Status: rejected` and a one-line reason; never reuse a merged number.
- A supersession error appears: the pair must agree — the new ADR lists `- Supersedes: NNNN`, the old one has `- Status: superseded by NNNN`, and NNNN is newer than the old number.
- A status is rejected by the validator: use one of `proposed`, `accepted`, `rejected`, `deprecated`, `superseded by NNNN`, `amended by NNNN`; free-form statuses break the lifecycle checks.
- The `adr/` directory has a README or template: the validator ignores markdown files whose names do not start with a digit.
- Teams argue that ADRs are bureaucracy: lower the count, not the quality — record only irreversible decisions and keep each one to a page.

## Primary Sources
- [Michael Nygard: Documenting architecture decisions](https://cognitect.com/blog/2011/11/15/documenting-architecture-decisions) · [ADR GitHub organization](https://adr.github.io/)
- [MADR: Markdown architectural decision records](https://adr.github.io/madr/) · [Thoughtworks: lightweight architecture decision records](https://www.thoughtworks.com/radar/techniques/lightweight-architecture-decision-records)
- [AWS Prescriptive Guidance: architectural decision records](https://docs.aws.amazon.com/prescriptive-guidance/latest/architectural-decision-records/adr-process.html) · [Microsoft Azure Well-Architected: maintain an architecture decision record](https://learn.microsoft.com/en-us/azure/well-architected/architect-role/architecture-decision-record)
