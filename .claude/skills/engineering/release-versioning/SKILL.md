---
name: release-versioning
description: "Version releases with SemVer from Conventional Commits: parse commit subjects, choose the bump, generate a user-facing changelog and refuse breaking changes without a major bump."
category: engineering
tags: [release, semver, changelog, conventional-commits, versioning, automation, engineering]
models: [sonnet, opus, gpt-6, gemini-3, glm-5]
version: 1.0.0
created: 2026-12-21
updated: 2026-12-21
author: ssrjkk
---

# Release Versioning

> A version number is a promise about compatibility. Let the commit log decide the next one — mechanically, not by mood.

## Quick Start
1. Write commit subjects as Conventional Commits (`feat(scope): …`, `fix: …`, `feat!: …`) and mark breaking changes with `!` or a `BREAKING CHANGE:` footer.
2. Save the subjects since the last tag as `commits.txt` and run `python release_bump.py 1.4.2 commits.txt`; it prints the next SemVer and the changelog section.
3. Tag the release `vX.Y.Z` on the commit you build, keep the version in one source of truth and put the bump step into CI.

## When to Use
- When publishing a library, CLI, API, service or app and consumers depend on version numbers.
- When release notes are assembled by hand at the last minute and always forget the breaking change.
- When several files carry a version and one of them is already out of date.
- For the tag and branch mechanics see `engineering/git-workflow`; for deciding what changed see `engineering/adr`; for how the notes read see `communications/no-slop-writing`.

## Best Practices
- **SemVer is a contract.** `MAJOR.MINOR.PATCH`: a breaking change to the public API bumps MAJOR, a backward-compatible feature bumps MINOR, a backward-compatible fix bumps PATCH. Pre-releases add a suffix (`1.5.0-rc.1`); build metadata (`+build.7`) never affects precedence.
- **Pre-1.0 is honest about instability.** In `0.y.z` anything may change; consumers pin the exact version and treat MINOR bumps as potentially breaking. `1.0.0` is the moment you promise the public API is stable.
- **Conventional Commits make the log machine-readable.** `type(scope)!: subject` with types `feat`, `fix`, `perf`, `docs`, `refactor`, `test`, `build`, `ci`, `chore`; `!` in the header or a `BREAKING CHANGE:` footer marks a breaking change; the subject is imperative, lowercase and one logical change per commit. Lint commit messages in CI so the release tool can trust them.
- **Bump by the highest rule, not by count.** Any breaking change → major; otherwise any `feat` → minor; otherwise any `fix` or `perf` → patch; `docs`, `chore`, `refactor`, `test`, `ci` and `build` alone do not trigger a release. Many fixes still bump the patch once.
- **The release tool owns the version.** Bump in CI from the last tag, not inside feature pull requests; keep the version in one source of truth (`pyproject.toml`, `package.json`), write it in the release commit and tag `vX.Y.Z` on the commit that is built.
- **Changelog for people, not for git.** Group by Breaking changes, Features, Fixes and Performance; rewrite subjects into user-facing wording with the scope ("parser: support aliases"), link issues or pull requests and add a migration note to every breaking entry.
- **Deprecate before you remove.** Announce, warn for at least one minor release and remove in the next major with a migration section in the notes. A breaking change hidden under `refactor:` or `fix:` is a review failure — the tool only sees markers, reviewers must see the change.
- **Hotfixes branch from the tag.** Patch the released line, tag the new patch version, then merge forward into the main branch; never swap artifacts under an existing version.
- **Verify the artifact.** After publishing, check that the installed package reports the tag's version and that the tag points to the built commit; an immutable artifact under a moved tag is a supply-chain problem (see `security/supply-chain`).

## Dependencies
Python 3.10+ and no packages for the example. A repository with Conventional Commit subjects and a CI or release script for the real automation.

## Examples

Commit subjects since the last tag (`commits.txt`), one breaking, one feature, one fix, one performance change and two non-user-facing commits:

```text
feat(parser): support aliases for repeatable flags
fix: handle an empty config file without crashing
docs: update the install guide
chore: bump dev dependencies
feat!: drop Python 3.8 support
perf(search): cache the token index per request
```

The release helper, `release_bump.py`: parses subjects, picks the next version by the highest rule and prints the grouped changelog; non-conventional lines are counted and skipped.

```python
from pathlib import Path
import re
import sys

PATTERN = re.compile(r"^(?P<type>[a-z]+)(?:\((?P<scope>[^)]+)\))?(?P<breaking>!)?: (?P<subject>.+)$")
SEMVER = re.compile(r"^(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)$")
SECTIONS = (("Breaking changes", "breaking"), ("Features", "feat"), ("Fixes", "fix"), ("Performance", "perf"))


def parse_commits(text: str) -> tuple[list[dict], list[str]]:
    """Split a commit subject log into conventional commits and skipped lines."""
    commits: list[dict] = []
    skipped: list[str] = []
    for line in text.splitlines():
        if not line.strip() or line.startswith("#"):
            continue
        match = PATTERN.match(line.strip())
        if match is None:
            skipped.append(line.strip())
            continue
        commit = match.groupdict()
        commit["breaking"] = bool(commit["breaking"])
        commits.append(commit)
    return commits, skipped


def bump(current: str, commits: list[dict]) -> tuple[str, str]:
    """Choose the next semantic version: breaking -> major, feat -> minor, fix/perf -> patch."""
    match = SEMVER.match(current)
    if match is None:
        raise ValueError(f"not a semantic version: {current}")
    major, minor, patch = (int(part) for part in match.groups())
    if any(commit["breaking"] for commit in commits):
        return f"{major + 1}.0.0", "major"
    if any(commit["type"] == "feat" for commit in commits):
        return f"{major}.{minor + 1}.0", "minor"
    if any(commit["type"] in ("fix", "perf") for commit in commits):
        return f"{major}.{minor}.{patch + 1}", "patch"
    return current, "none"


def changelog(version: str, commits: list[dict]) -> list[str]:
    """Group user-facing entries by kind; docs, chores and refactors stay out of the release notes."""
    lines = [f"## {version}"]
    for title, kind in SECTIONS:
        if kind == "breaking":
            entries = [commit for commit in commits if commit["breaking"]]
        else:
            entries = [commit for commit in commits if not commit["breaking"] and commit["type"] == kind]
        if not entries:
            continue
        lines.append(f"### {title}")
        for commit in entries:
            scope = f"{commit['scope']}: " if commit["scope"] else ""
            lines.append(f"- {scope}{commit['subject']}")
    return lines


if __name__ == "__main__":
    commits, skipped = parse_commits(Path(sys.argv[2]).read_text(encoding="utf-8"))
    next_version, kind = bump(sys.argv[1], commits)
    print(f"current: {sys.argv[1]}")
    print(f"next: {next_version} ({kind})")
    print("\n".join(changelog(next_version, commits)))
    if skipped:
        print(f"skipped non-conventional lines: {len(skipped)}")
```

What the helper prints for `python release_bump.py 1.4.2 commits.txt` — a major bump, breaking entry first, and `docs`/`chore` kept out of the notes:

```text
current: 1.4.2
next: 2.0.0 (major)
## 2.0.0
### Breaking changes
- drop Python 3.8 support
### Features
- parser: support aliases for repeatable flags
### Fixes
- handle an empty config file without crashing
### Performance
- search: cache the token index per request
```

How the bump is chosen:

```text
commit contains            next version from 1.4.2     example
breaking (! or footer)     2.0.0  major                feat!: drop Python 3.8 support
feat without breaking      1.5.0  minor                feat(parser): support aliases
fix or perf only           1.4.3  patch                fix: handle an empty config file
docs, chore, refactor,     1.4.2  none (no release)     docs, test, ci, build, style
test, ci, build, style
0.y.z caveat               treat minor as major        0.4.2 + feat -> 0.5.0 may break consumers
```

## Step-by-Step
1. Agree on the public API and on the commit convention; add a commit-message linter to CI for pull requests and squash titles.
2. Collect the Conventional Commit subjects since the last tag; mark breaking changes with `!` or a `BREAKING CHANGE:` footer in the commit or PR description.
3. Run `python release_bump.py <current-version> commits.txt` and review the generated section: rewrite vague subjects into user-facing lines, add migration notes for breaking entries.
4. Update the version in the single source of truth, commit the release, tag it `vX.Y.Z` and build the artifact from that tag.
5. Publish, verify the installed artifact reports the tag version and point the changelog link at the tag.
6. Merge forward or cherry-pick the release commit so the main branch and the tag never diverge.
7. After an incident, check that no breaking change slipped in under `fix:` or `refactor:`; tighten the review checklist if it did.

## Validation
- `python release_bump.py 1.4.2 commits.txt` exits 0 and prints the nine documented lines: `next: 2.0.0 (major)`, four grouped sections and no `docs`/`chore` entries.
- `bump("1.4.2", …)` returns `1.4.2`/`none` for docs-only commits, `1.4.3`/`patch` for a fix or perf commit, `1.5.0`/`minor` for a feature and `2.0.0`/`major` when any commit is breaking; invalid current versions raise `ValueError`.
- Non-conventional lines are skipped and counted, never silently treated as a fix or a feature; the changelog lists breaking entries before features, fixes and performance.
- The helper works on one-line subjects; breaking changes declared only in a `BREAKING CHANGE:` footer need that footer folded into the subject or parsed by your release tool before running it.

## Troubleshooting
- The release tool missed a breaking change: it was described only in prose or hidden under `refactor:`; mark it with `!` or a footer and change the API review habit, not the tool.
- Two pull requests bump the version differently: versions are bumped in CI from the last tag, never in feature branches.
- The changelog reads like a git log: rewrite subjects with user-facing wording and scopes in the pull request; keep the raw subject in the commit.
- A consumer broke on a patch release: a bug fix changed observable behavior; revert it, ship it as a major, or document why the old behavior was never part of the contract.
- The installed package reports a different version than the tag: the build did not read the single source of truth or the wrong commit was tagged; fix the pipeline and republish a new version, never move the tag.
- Hotfix and main diverge: branch hotfixes from the tag and merge forward immediately; add a check that the tag commit is an ancestor of main.

## Primary Sources
- [Semantic Versioning 2.0.0](https://semver.org/) · [Conventional Commits 1.0.0](https://www.conventionalcommits.org/en/v1.0.0/)
- [Keep a Changelog 1.1.0](https://keepachangelog.com/en/1.1.0/) · [commitlint](https://commitlint.js.org/)
