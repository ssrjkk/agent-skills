---
name: gitlab-ci
description: "Write minimal GitLab jobs and distinguish runner execution, CI Lint, caches and artifacts."
category: devops
tags: [gitlab, ci-cd, pipelines, runner, devops]
models: [sonnet, opus, gpt-6, gemini-3, glm-5]
version: "1.1.0"
created: 2026-05-14
updated: 2026-12-30
---
# GitLab CI/CD

## When to Use

Use a small job to validate your runner contract before building a deployment pipeline. This job processes synthetic text only; it needs no secret or artifact from another project.

## Quick Start

Save as `.gitlab-ci.yml`. The image field assumes a container-capable runner; a shell executor instead runs on the runner host. Copy the job’s multiline script into `smoke.sh` and run it in a disposable directory with a POSIX shell. For an authorized GitLab project use CI Lint as a separate check.

## Examples

<!-- devops-contract-smoke -->
```yaml
stages:
  - test

smoke:
  stage: test
  image: alpine:3.22
  timeout: 5 minutes
  script:
    - |
      printf '%s\n' alpha beta > sample.txt
      test "$(wc -l < sample.txt)" -eq 2 || exit 1
      printf 'fixture OK\n' > result.txt
  artifacts:
    paths:
      - result.txt
    expire_in: 1 day
```

```bash
sh -eu smoke.sh
cat result.txt
```

## Step-by-Step

Start with one test stage. Keep reusable dependencies in controlled caches and use artifacts for outputs needed by people or downstream jobs. Explain rules for merge-request versus branch pipelines before introducing workflow rules. Restrict access to any later deployment credentials.

Keep artifacts and cache distinct: cache may be evicted or restored from an earlier job, while artifacts are the explicit outputs of a successful job. Validate the intended file is nonempty before archiving; do not hide a failed test behind a later successful command. For merge requests, review variable protection, runner tags and the effective merged CI configuration before running jobs that need credentials. Never rely on an unprotected branch for access to a protected deployment variable.

## Validation

Expect a two-line sample file and `result.txt` containing `fixture OK`. Confirm artifact upload and retention in a real runner when authorized; `expire_in` is not a guarantee of immediate deletion.

## Limits and Troubleshooting

Local shell replay does not check GitLab schema, merged includes, container image resolution, runner selection or upload. For a pending job review runner assignment, executor, tags and protection settings before editing scripts.

## References

- [CI YAML reference](https://docs.gitlab.com/ci/yaml/)
- [CI Lint](https://docs.gitlab.com/ci/yaml/lint/)
- [Job artifacts](https://docs.gitlab.com/ci/jobs/job_artifacts/)
