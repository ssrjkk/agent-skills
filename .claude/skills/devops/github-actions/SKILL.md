---
name: github-actions
description: "Design and statically validate least-privilege GitHub Actions workflows; replay harmless steps locally before remote CI."
category: devops
tags: [github-actions, ci, cd, workflows, automation, pipelines, github]
models: [sonnet, opus, gpt-6, gemini-3, glm-5]
version: "1.1.0"
created: 2026-09-20
updated: 2026-12-30
author: ssrjkk
---
# GitHub Actions

## When to Use

Use this workflow to learn job structure without third-party actions, checkout, credentials or a deploy trigger. Pull-request workflows should not be granted production privileges merely to run tests.

## Quick Start

Save as `.github/workflows/offline-fixture.yml`. Run the optional local checker actionlint; you can also replay the multiline shell step in a disposable Bash working directory.

## Examples

<!-- devops-contract-smoke -->
```yaml
name: Offline fixture
on:
  push:
  pull_request:
permissions: {}
jobs:
  smoke:
    runs-on: ubuntu-24.04
    timeout-minutes: 5
    steps:
      - name: Check line count
        shell: bash
        run: |
          printf '%s\n' alpha beta > sample.txt
          test "$(wc -l < sample.txt)" -eq 2
          printf 'fixture OK\n'
```

```bash
actionlint .github/workflows/offline-fixture.yml
```

## Step-by-Step

Declare only needed token permissions; this workflow needs none. Separate privileged release workflows from untrusted PR inputs. Pin third-party actions to a verified full commit SHA and use designated update automation. Restore caches only as an optimization; preserve artifacts deliberately.

Treat PR titles, branch names, issue text and artifact contents as untrusted input: pass input through environment variables and quote it in shell commands rather than inserting expressions into scripts. Make a failed command stop the job, and review permissions per job rather than adding a repository-wide write token. Check cache keys against the lockfile and OS; compare results with a clean cache if a build differs. A green job is evidence for the commit and matrix it actually ran, not proof that every deployment works.

## Validation

A successful local step prints `fixture OK`. Keep it fail-fast so a later print cannot mask an earlier error. On an approved repository, review event filtering, token policy and actual runner logs separately.

## Limits and Troubleshooting

Local lint and Bash replay are not a hosted workflow run and do not validate branch protection, secrets, quotas or runner provisioning. Use the Actions UI to distinguish whether a workflow was not triggered, queued or failed its job.

## References

- [Workflow syntax](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax)
- [Secure use](https://docs.github.com/en/actions/reference/security/secure-use)
- [actionlint](https://github.com/rhysd/actionlint)
