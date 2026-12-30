---
name: jenkins
description: "Use Declarative Jenkins stages with bounded jobs and intentionally archived artifacts."
category: devops
tags: [jenkins, ci, cd, pipelines, declarative, agents, credentials]
models: [sonnet, opus, gpt-6, gemini-3, glm-5]
version: "1.1.0"
created: 2026-09-29
updated: 2026-12-30
author: ssrjkk
---
# Jenkins Pipeline

## When to Use

Use a versioned Jenkinsfile when your team already operates Jenkins and its agents. This sample needs a Unix agent with a shell and does not check out application code or use credentials.

## Quick Start

Save as `Jenkinsfile`. Validation requires an authorized controller with Declarative Pipeline plugins. For local replay, copy the body into `smoke.sh` in a disposable directory and convert each doubled backslash to one, as Groovy does in this string.

## Examples

<!-- devops-contract-smoke -->
```groovy
pipeline {
    agent any

    options {
        skipDefaultCheckout()
        timeout(time: 5, unit: 'MINUTES')
    }

    stages {
        stage('Smoke') {
            steps {
                sh '''
                  printf '%s\\n' alpha beta > sample.txt
                  test "$(wc -l < sample.txt)" -eq 2 || exit 1
                  printf 'fixture OK\\n' > result.txt
                '''
                archiveArtifacts artifacts: 'result.txt'
            }
        }
    }
}
```

```bash
sh -eu smoke.sh
cat result.txt
```

## Step-by-Step

Keep controllers separate from build execution and select an appropriate agent label in shared environments. Bound pipeline time, minimize plugin scope, and isolate untrusted checkouts. Archive only intentional output; do not pass secrets in pipeline source or expose them in command output.

Prefer a disposable, specifically labeled agent for untrusted build code instead of a shared controller or a long-lived agent. Treat archived files and logs as potentially sensitive: choose only necessary paths, set a retention policy and do not publish workspace-wide archives. Distinguish deterministic source/test failures from transient agent allocation failures; do not add unconditional retries to stages that have side effects. Keep the generated fixture separate from credentials and inspect the archived output rather than accepting a successful stage label alone.

## Validation

The shell body should produce `result.txt` containing `fixture OK`. Use the official pipeline linter and then verify the named stage and archived output on an authorized disposable controller/agent.

## Limits and Troubleshooting

A local shell pass does not prove Jenkins Declarative grammar, CPS, plugins, queue, agent or archive behavior. Controller setup and production deployment are outside this example. If a job stalls, distinguish queue wait, agent allocation and an active step.

## References

- [Pipeline syntax](https://www.jenkins.io/doc/book/pipeline/syntax/)
- [Declarative linter](https://www.jenkins.io/doc/book/pipeline/development/#linter)
- [Archive artifacts](https://www.jenkins.io/doc/pipeline/steps/core/#archiveartifacts-archive-the-artifacts)
