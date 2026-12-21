---
name: supply-chain
description: "Harden the dependency and build supply chain: pinned hashes, lockfiles, immutable CI actions, SBOM and provenance, checked by a requirements auditor."
category: security
tags: [security, supply-chain, dependencies, lockfile, sbom, slsa, provenance, ci, audit]
models: [sonnet, opus, gpt-6, gemini-3, glm-5]
version: 1.0.0
created: 2026-12-21
updated: 2026-12-21
author: ssrjkk
---

# Software Supply Chain

> Your product is every dependency, every build step and every action you did not write — and an attacker only needs one of them.

## Quick Start
1. Find the file that actually installs dependencies in deploy: `requirements.txt`, a lockfile, `package.json` or a CI workflow.
2. Run the requirements auditor from Examples on the deploy requirements file; fix unpinned ranges, missing hashes, extra indexes, editable installs and mutable sources.
3. Move outward: lockfiles everywhere, CI actions pinned by commit SHA, least-privilege tokens, an SBOM per release and provenance for published artifacts.

## When to Use
- When adding or updating dependencies, a package registry, a build step or a GitHub Action.
- When preparing a release pipeline or answering a security questionnaire about SBOM, provenance or dependency review.
- When a deploy installs with `pip install -r requirements.txt` without hashes or `npm install` instead of `npm ci`.
- For secrets in code and CI use `security/secrets-management`; for application vulnerabilities use `security/owasp-web-security`; for HTTP headers use `security/security-headers`.

## Best Practices
- **Pin everything that reaches production.** Python: `name==version` with `--hash=sha256:…` in a compiled lock file and `pip install --require-hashes --no-deps -r requirements.txt`. Node: `package-lock.json` committed and `npm ci`. Go: `go.sum` with `-mod=readonly`. Rust: `Cargo.lock` with `--locked`. Ranges (`>=`, `^`, `~=`) belong to development, not to a deploy lock.
- **No extra indexes, no trusted hosts, no editable installs in deploy.** `--extra-index-url` and `--find-links` open dependency confusion; `--trusted-host` disables TLS checks; `-e .` and local paths make builds unreproducible. One HTTPS index, exact versions, verified hashes.
- **Mutable references are a backdoor.** Direct URLs must pin a 40-character commit hash or an archive with `#sha256=`; `@main`, `latest` and tags can be moved by whoever owns the repository.
- **Pin CI actions by commit SHA.** `uses: owner/action@<40-char-sha> # v4.1.2`; a tag is mutable. Keep `permissions: {}` at workflow level and grant the minimum per job, especially for `pull_request_target` and workflows with secrets.
- **Generate and keep an SBOM.** CycloneDX or SPDX for every release, stored with the artifact; it is what lets you answer "are we affected?" in minutes when the next incident lands.
- **Provenance and signing for what you publish.** Build in CI from a tagged commit, publish with npm provenance, PyPI attestations or Sigstore/cosign signatures, and let consumers verify the artifact came from your pipeline, not a laptop.
- **Watch for typosquatting and takeovers.** Before adding a dependency check the exact package name, maintainers, release history and download counts; prefer fewer, well-maintained packages; be careful with post-install scripts (`npm ci --ignore-scripts` where possible).
- **Automate the boring checks.** Dependency review on pull requests, `pip-audit`/`npm audit`/Dependabot or Renovate with grouped updates, OpenSSF Scorecard for critical dependencies, and a job that runs this auditor on the deploy lock file.
- **Respond with a plan.** Know which versions are deployed where, how to rebuild from source, and how to patch or roll back within your SLA; a vulnerability you cannot locate in production is an outage waiting to happen.

## Dependencies
Python 3.10+ and no packages for the auditor. `pip`, `npm` or other package managers are only needed to generate real lock files.

## Examples

The auditor reads a deploy requirements file and exits 1 on every problem it finds:

```python
from pathlib import Path
import re
import sys

PINNED = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]*(\[[A-Za-z0-9,._-]+\])?==[^\s;=]+$")
HASH = re.compile(r"--hash=sha256:[0-9a-f]{64}\b")
COMMIT = re.compile(r"@[0-9a-f]{40}\b")
ARCHIVE = re.compile(r"#sha256=[0-9a-f]{64}\b")


def audit(text: str) -> list[str]:
    problems: list[str] = []
    for number, raw in enumerate(text.splitlines(), 1):
        line = raw.split(" #", 1)[0].strip()
        if not line or line.startswith("#"):
            continue
        if line.startswith(("-e ", "--editable")):
            problems.append(f"{number}: editable-install remove editable or local installs from a deploy lock file")
            continue
        if line.startswith("--trusted-host"):
            problems.append(f"{number}: trusted-host remove --trusted-host; TLS verification must stay on")
            continue
        if line.startswith(("--extra-index-url", "--find-links", "-f ")):
            problems.append(f"{number}: extra-index avoid extra indexes: they enable dependency confusion")
            continue
        if line.startswith(("--index-url", "-i ")):
            if "https://" not in line:
                problems.append(f"{number}: index-url use an https index URL")
            continue
        if line.startswith("-"):
            problems.append(f"{number}: option unexpected option {line.split()[0]}")
            continue
        if " @ " in line:
            if "https://" not in line or not (COMMIT.search(line) or ARCHIVE.search(line)):
                problems.append(f"{number}: mutable-source pin direct references to https URLs with a 40-character commit hash or #sha256=")
            continue
        if line.startswith(("./", "../", "/", "http://", "file:")):
            problems.append(f"{number}: mutable-source install from an index or a pinned https URL, not a local path")
            continue
        spec = line.split()[0]
        if not PINNED.fullmatch(spec):
            problems.append(f"{number}: unpinned pin exact versions with == and no range operators: {spec}")
        if not HASH.search(line):
            problems.append(f"{number}: missing-hash add --hash=sha256:... so pip can run with --require-hashes: {spec}")
    return problems


if __name__ == "__main__":
    problems = audit(Path(sys.argv[1]).read_text(encoding="utf-8"))
    print("\n".join(problems) if problems else "Requirements OK")
    raise SystemExit(1 if problems else 0)
```

A typical weak deploy file (`requirements-weak.txt`): eight findings covering ranges, missing hashes, a branch reference, an editable install, a trusted host and an extra index.

```text
# requirements.txt used for deploys
requests>=2.31
flask==3.0.0
internal-tools @ git+https://github.com/acme/internal-tools.git@main
-e ./local-pkg
--trusted-host pypi.example.com
--extra-index-url http://mirror.example.com/simple
numpy==2.1.0 --hash=sha256:abc123
```

A hardened deploy lock file (`requirements-strong.txt`): one HTTPS index, exact pins, hashes, an environment marker and immutable direct references.

```text
# Deploy lock file. Install with: pip install --require-hashes --no-deps -r requirements.txt
--index-url https://pypi.org/simple
flask==3.0.0 --hash=sha256:1111111111111111111111111111111111111111111111111111111111111111
numpy==2.1.0 --hash=sha256:2222222222222222222222222222222222222222222222222222222222222222
requests==2.32.3 --hash=sha256:3333333333333333333333333333333333333333333333333333333333333333
tomli==2.0.1 ; python_version < "3.11" --hash=sha256:4444444444444444444444444444444444444444444444444444444444444444
internal-tools @ https://files.example.com/internal_tools-1.0.0-py3-none-any.whl#sha256=5555555555555555555555555555555555555555555555555555555555555555
```

The wider checklist this skill covers, beyond one file:

```text
pins        exact versions + hashes in deploy locks (pip --require-hashes, npm ci, go -mod=readonly, cargo --locked)
sources     one HTTPS index; no extra-index-url, find-links, trusted-host, editable or local paths
references  direct URLs pinned by 40-char commit hash or #sha256=; never @main, tags or "latest"
ci          actions pinned by commit SHA; permissions: {} at top; minimal per-job tokens; no secrets on pull_request_target
sbom        CycloneDX or SPDX per release, stored with the artifact
provenance  build in CI from a tag; npm provenance, PyPI attestations or Sigstore signatures
hygiene     verify names against typosquatting; review post-install scripts; dependency review on PRs
```

## Step-by-Step
1. Inventory every place dependencies enter production: lock files, Dockerfiles, CI workflows, serverless build steps and registry settings.
2. Run the auditor on each deploy requirements file; fix unpinned ranges, missing hashes, extra indexes, trusted hosts and editable installs.
3. Regenerate lock files with hashes (`pip-compile --generate-hashes`, `pip download` + hashes, `npm install --package-lock-only`) and switch installs to `--require-hashes --no-deps` or `npm ci`.
4. Pin every CI action to a commit SHA, set workflow-level `permissions: {}` with minimal per-job grants, and check triggers that expose secrets.
5. Add dependency review, an audit step and SBOM generation to the pipeline; store the SBOM and provenance next to the release artifact.
6. Before adding a new dependency, check its exact name, maintainers, release history and install scripts; prefer fewer packages.
7. Rehearse the incident: pick a known vulnerable version, find it through the SBOM, patch it and redeploy within your target time.

## Validation
- The auditor exits 1 on the weak file with eight findings: `unpinned`, `missing-hash`, `mutable-source`, `editable-install`, `trusted-host` and `extra-index`; it exits 0 with `Requirements OK` on the hardened file.
- Every deploy requirements file in the repository passes the auditor in CI, and installs run with `--require-hashes --no-deps` (or the ecosystem's frozen-install equivalent).
- CI workflows pin third-party actions by 40-character commit SHA and declare minimal `permissions`.
- A release artifact has an SBOM and provenance or signature attached, and the rehearsal in Step-by-Step found and patched a known vulnerable version.
- The auditor checks one requirements format; it does not replace vulnerability scanning, lock-file review for npm, Go or Rust, or a build-system audit.

## Troubleshooting
- `pip install --require-hashes` rejects a requirement: every transitive dependency must also be pinned with a hash; generate the whole lock file, not a subset.
- A private package needs another index: host it on the same index or mirror it behind one HTTPS index with hashes; do not add `--extra-index-url` and hope names do not collide.
- CI breaks after pinning actions by SHA: keep the version in a trailing comment (`@<sha> # v4.1.2`) and use Dependabot or Renovate to update the SHA with the tag.
- `npm ci --ignore-scripts` breaks a native package: allow scripts only for the specific package (npm `allow-scripts` tooling) or rebuild it in a controlled step; do not re-enable scripts for everything.
- The SBOM misses OS packages: generate a second SBOM for the container image (for example Syft) and keep both with the release.
- Dependencies cannot be patched within the SLA: remove the feature that needs the package or isolate it behind a boundary and document the residual risk.

## Primary Sources
- [SLSA: supply-chain levels for software artifacts](https://slsa.dev/) · [OpenSSF Scorecard](https://github.com/ossf/scorecard)
- [pip: secure installs and hash-checking mode](https://pip.pypa.io/en/stable/topics/secure-installs/) · [CycloneDX SBOM standard](https://cyclonedx.org/) · [SPDX](https://spdx.dev/)
- [OWASP: Vulnerable Dependency Management Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Vulnerable_Dependency_Management_Cheat_Sheet.html)
- [GitHub Docs: security hardening for GitHub Actions](https://docs.github.com/en/actions/security-for-github-actions/security-guides/security-hardening-for-github-actions) · [npm provenance](https://docs.npmjs.com/generating-provenance-statements) · [PyPI attestations](https://docs.pypi.org/attestations/)
