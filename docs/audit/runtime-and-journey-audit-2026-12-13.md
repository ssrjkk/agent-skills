# Runtime and reader journey audit

13 December 2026 UTC. The full public [native job run](https://github.com/ssrjkk/agent-skills/actions/runs/49067367361)
exercised the published artifacts from `bbefc54e`:

- [MongoDB 8.0.40](https://github.com/ssrjkk/agent-skills/actions/runs/49067367361/job/150932729373):
  the exact local PyMongo fixture returned the expected two ordered rows.
  No replica set, query-plan or authentication result is claimed.
- [Elasticsearch 9.6.0](https://github.com/ssrjkk/agent-skills/actions/runs/49067367361/job/150932729756):
  the exact EN/RU tests passed against a real TLS-protected loopback server;
  checked anonymous rejection, file role and query output. No throughput,
  ranking quality or distributed deployment claim.
- [SwiftUI](https://github.com/ssrjkk/agent-skills/actions/runs/49067367361/job/150932729638):
  macOS host assertions ran; both code variants linked against the iOS
  Simulator SDK. That run did not cover simulator interactions; the
  [separate UI run](swiftui-simulator-interaction-2026-12-13.md) covered
  the counter interaction. Assistive technology and Unity runtime remain
  unverified.

## Browser and distribution regressions

A slow optional ledger delayed ordinary library searches. Search now renders
from the index immediately; explicitly evidence-filtered searches wait for
the ledger, retain their filters on error, and never return unverified
matches as though they were verified. Enhancing existing cards preserves the
focused link. Regression checks simulate a held optional response and a 503.

Reading-language links to shared files now carry the chosen language even
when browser storage is unavailable. Roadmap headers no longer obscure
deep-linked stages or keyboard focus. Chromium checks both prior failures
plus reverse keyboard navigation at phone and desktop widths.

The Python remote registry now requires a direct HTTPS endpoint, refuses
redirects, and retains response limits and validation. npm uses the same
declared file set in checkout and tarball installs, honors a documented
OpenCode path and explicit target, and bundles its MIT notice and README.
No distribution was released to a package registry.

## Companion guides

Maps 01–03 now include primary references and checked exercises: exact
Bash/awk with ordinary failure cases, exact standard-library Go cancellation,
and provider-free Terraform planning. No cluster, Docker daemon, cloud,
remote state or live infrastructure was used.
