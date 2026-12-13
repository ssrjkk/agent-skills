---
name: git-workflow
description: "Use Git effectively: branching, commits, rebase vs merge, history hygiene, conflict resolution, and collaboration workflows. Use for any git-based project."
category: engineering
tags: [git, github, branching, rebase, merge, commits, collaboration, vcs]
models: [sonnet, opus, gpt-6, gemini-3, glm-5]
version: "1.1.0"
created: 2026-09-25
updated: 2026-12-13
author: ssrjkk
---
# Git Workflow

Separate working-tree edits, local history, and shared history. The safest recovery depends on what has already been published.

## Quick Start

Use Git 2.28+ and Bash. Run the recipe only from a new, disposable directory outside any checkout. It creates no remote and makes no network calls.

## When to Use

- Before changing code: inspect status and staged changes. Never assume a file or branch is disposable.
- For shared commits, prefer a revert or coordinated corrective commit. Rebase unpublished work only after checking the repository's policy.

## Step-by-Step

1. Run `git status --short --branch` and inspect existing changes. Do not clean or reset unrelated changes.
2. Base new work on the intended branch, stage specific paths, and inspect `git diff --cached`.
3. Test the actual result before publishing. Integration policy comes from the repository; a merge commit, squash, and rebase have different history semantics.
4. Preserve published history. Use `git revert` to add a corrective commit; inspect the target first. Merge commits need a separately reviewed mainline choice.

## Examples

Create a local history and undo one integrated change without rewriting prior commits:

```bash
git init --initial-branch=main .
git config user.name "Local Git Skill"
git config user.email "lab@example.test"
printf 'baseline
' > example.txt
git add -- example.txt
git commit -m "Add baseline"

git switch -c feat/edit
printf 'changed
' > example.txt
git add -- example.txt
git commit -m "Change example"

git switch main
git merge --ff-only feat/edit
git revert --no-edit HEAD
```

Inspect that repository, still inside the temporary directory:

```bash
git merge-base --is-ancestor feat/edit main
git show main:example.txt
git status --porcelain
```

## Validation

- The feature tip is an ancestor of the corrected `main`, the visible file is restored, and the working tree is clean.
- History and file state are separate checks. A patch may be absent while its original commit remains in history. Reverting a committed secret does not remove it from history; rotate it and follow the repository's incident process.

## Troubleshooting

- Rebase conflict: inspect files, resolve, stage only reviewed changes, then use `git rebase --continue`; if unsure, `git rebase --abort` stops the in-progress operation.
- Lost tip: use `git reflog` and create a recovery branch at the identified commit; do not blindly use `reset --hard`.
- Non-fast-forward rejection: fetch and inspect both sides first, then integrate or coordinate. A forced update can erase someone else's work and is not a default remedy.

## References

- [git-init](https://git-scm.com/docs/git-init)
- [git-merge-base](https://git-scm.com/docs/git-merge-base)
- [git-revert](https://git-scm.com/docs/git-revert)
- [git-rebase](https://git-scm.com/docs/git-rebase)
