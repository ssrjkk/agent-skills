# Companion guides 04–09: practical acceptance checkpoints

Six guides were aligned with the current first-party docs and checked using the
examples shipped in the Markdown, not independent stand-ins.

| Guide | Reproduced checkpoint | What it does not prove |
|---|---|---|
| 04 Kubernetes and cloud | Service selectors and target port agree with the Deployment and readiness probe; an altered port is rejected. | No cluster or Kubernetes API executed. |
| 05 Observability and DevSecOps | Promtool 3.5.0 validates the exact rule: high error ratio fires, low error ratio and no traffic do not. A changed threshold breaks the test. | No Prometheus service, live traffic or notification sent. |
| 06 SRE and platform engineering | A two-window budget calculation handles healthy and unhealthy examples and separates missing data from a measured zero. | No production SLO or alert verified. |
| 07 Pet project blueprint | Ephemeral loopback HTTP server answers the documented synthetic JSON route and rejects an unknown route. | No Docker, Terraform deployment, production configuration or third party. |
| 08 Interview preparation | Linux temporary-file example reads the original content via its open descriptor after unlink, and verifies the failure after close. | Does not diagnose any actual disk or production mount. |
| 09 Incident troubleshooting | Eight synthetic triage cases separate next read-only checks from insufficient evidence. | No real incidents, cluster, logs, credentials or writes. |

Updated claims include retired ingress-nginx, version-specific etcd restore,
PDB and probe semantics, alert reset and missing-data behavior, resource
limits versus requests, CLI scopes, and safe rollback and postmortem language.
The 32 first-party references were checked when preparing the batch.

The tests are in `tests/test_cloud_observability_sre_guide_acceptance.py` and
`tests/test_guides_07_09_local_checkpoints.py`. Set `GUIDE_MAPS_PROMTOOL` to
the path of a trusted promtool 3.5.0 binary for the optional native rule test.
No environments or customer data are required.
