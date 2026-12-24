<img src="assets/logo.svg" width="72" alt="Agent Skills logo">

# Agent Skills Library

**Give your coding agent a playbook, not another vague prompt.** Browse reusable
`SKILL.md` instructions in English and Russian, or learn the same workflow in a
hands-on exercise. Built by [ssrjkk](https://github.com/ssrjkk).

[Catalog](https://ssrjkk.github.io/agent-skills/) · [Academy](https://ssrjkk.github.io/agent-skills/academy/) · [Русский](README.ru.md) · [Contribute](CONTRIBUTING.md)

## Try it in five minutes

| I want to… | Start here |
| --- | --- |
| See what a skill helps me do | [Find a checkout bug in the browser](https://ssrjkk.github.io/agent-skills/academy/qa.html), then open the [pytest skill](.claude/skills/qa/pytest/SKILL.md). No account or installation. |
| Run something locally | Run `python examples/first-skill/run.py` from a reviewed checkout. The [self-contained demo](examples/first-skill/README.md) uses only the standard library and shows one failing boundary case becoming three passing checks. |
| Add a skill without changing my agent setup | With the SDK installed from this checkout, run `agent-skills search pytest`, then `agent-skills export --name pytest --target portable-pytest-en --language en`. Inspect the exported `SKILL.md` before copying it to an agent. |

<details>
<summary>Catalog preview</summary>

[<img src=".github/site-preview.png" width="800" alt="Agent Skills catalog preview">](https://ssrjkk.github.io/agent-skills/)

</details>

A skill is an instruction file, not an installed model or integration. Start
with the [client and model compatibility notes](.claude/MODELS.md) if you need
to check support. If a playbook saves you time, a star helps others find it.
Fork when you want to change or contribute a workflow.

## Install from a reviewed Git revision

Clone into a normal working directory, not an agent's skills folder. This exact
revision includes the revised runnable pytest lesson and the portable exporter.
Review it before installing.

```bash
git clone --no-checkout https://github.com/ssrjkk/agent-skills.git &&
cd agent-skills &&
git checkout --detach e7e29f74eba0be7f59ae96a812218a912253a385
```

From that reviewed checkout:

```bash
python3 -m venv .venv-agent-skills &&
.venv-agent-skills/bin/python -m pip install . &&
.venv-agent-skills/bin/agent-skills search pytest &&
.venv-agent-skills/bin/agent-skills export --name pytest --target portable-pytest-en --language en
```

Open `portable-pytest-en/pytest/SKILL.md`. To get Russian as the primary language,
use `--target portable-pytest-ru --language ru` instead. Export requires a **new**
directory and never writes to an agent profile.

<details>
<summary>Windows: try the same reviewed checkout without changing PATH</summary>

Complete the Git checkout above first, or run the following from its repository
directory in PowerShell:

```powershell
git checkout --detach e7e29f74eba0be7f59ae96a812218a912253a385
if ($LASTEXITCODE -ne 0) { throw 'Could not check out the reviewed revision' }
py -3 -m venv .venv-agent-skills
if ($LASTEXITCODE -ne 0) { throw 'Could not create the SDK environment' }
.\.venv-agent-skills\Scripts\python.exe -m pip install .
if ($LASTEXITCODE -ne 0) { throw 'Could not install the SDK' }
.\.venv-agent-skills\Scripts\agent-skills.exe search pytest
.\.venv-agent-skills\Scripts\agent-skills.exe export --name pytest --target portable-pytest-en --language en
```

</details>

**Registry status:** the published [PyPI 4.1.1](https://pypi.org/project/agent-skills-library/4.1.1/) wheel lacks the bundled skills; local search and install need a separate checkout. The
unscoped npm name `agent-skills-library` currently points to an unrelated package. Use the reviewed
checkout above, or run `node ./npm/bin/agent-skills.js list` from it. Do not substitute a bare npm/npx
registry command.

Version 4.1.2 is prepared in source as a replacement for the incomplete 4.1.1
distribution. A local wheel or green CI alone is not evidence of a public release.
Use the reviewed Git revision until the exact public replacement passes the
[package release checks](https://github.com/ssrjkk/agent-skills/blob/main/docs/PACKAGE-RELEASE.md). The npm archive remains
private; no new registry name is implied.

## What is this?

A bilingual library of editorial skill sources, with a separate export for the
[Agent Skills specification](https://agentskills.io/specification). The sources
include catalog fields used by our SDK. Use the exported primary `SKILL.md`
when you want to share or install a portable skill.

The library ships with a Python SDK + CLI for validation, quality scoring,
cataloging and search, all enforced in CI.

## Quick Start

```bash
# Install this checkout into your active virtual environment
python -m pip install .

# Explore the library (both `agent-skills` and `claude-skills` work)
agent-skills stats          # Library statistics
agent-skills search <query> # Search skills
agent-skills search fastapi --remote # Search the published registry
agent-skills validate       # Validate all skills (EN + RU)
agent-skills quality        # Quality analysis
agent-skills catalog        # Rebuild skills_catalog.json
```

If the remote registry is unavailable or invalid, the command exits with an error.
Run the same search without `--remote` to use the local library.

## Using the skills with your agent

Export one skill, or omit `--name` to export the full library to a new folder:

```bash
agent-skills export --name pytest --language ru --target portable-pytest-ru
agent-skills export --language en --target portable-library-en
```

The chosen language is the actual `<slug>/SKILL.md`, not a sidecar that may be
ignored by the client. After reviewing it, copy the **skill directory** into your
client's project skills root. Do not copy the editorial `.claude/skills` tree
as a standards-validated export. `agent-skills install` still copies those
original library files for existing workflows.

| Agent | Project skills root |
| --- | --- |
| Claude Code | `.claude/skills/` |
| [OpenCode](https://opencode.ai/docs/skills/#discovery) | `.opencode/skills/` |
| Cursor | `.cursor/skills/` |
| Windsurf | `.windsurf/skills/` |

CI validates both exported languages with the [official reference validator](https://github.com/agentskills/agentskills/tree/83021e2be457a9b6679148719c1f6074f0ad975e/skills-ref).
That establishes the file-format check, not behavior in every client or model.

## Stats

| Metric | Value |
|--------|-------|
| Total skills | **153** |
| Russian translations | **153 (100%)** |
| Domains | **20** |
| Quality gate | **90% minimum automated structure score per skill** ([CI](https://github.com/ssrjkk/agent-skills/actions/workflows/validate.yml)) |
| Test coverage | **93%** (CI gate: `--cov-fail-under=90`) |
| License | MIT |

Only skills that pass validation without errors are
kept on `main` — the catalog is rebuilt and re-verified on every change.

## Skills by domain

| Domain | Skill | Description |
|--------|-------|-------------|
| `ai` | `agent-development` | Build bounded agents with explicit tool validation, stopping rules and repeatable offline evaluations. |
| `ai` | `context-engineering` | Curate LLM context windows for quality and cost: system prompts, compaction, just-in-time retrieval, progressive disclosure, and token budgets. Use for effective agent context. |
| `ai` | `embeddings` | Work with text embeddings: model selection, vectorization, similarity, clustering, and caching for search and retrieval. Use for semantic representation of text. |
| `ai` | `few-shot-learning` | Designs and curates few-shot examples to guide LLM behavior, including example selection, formatting, and ordering. Use for task specification without fine-tuning. |
| `ai` | `function-calling` | Implement LLM function/tool calling: schemas, multi-call handling, validation, error recovery, and structured execution. Use for agent tool use. |
| `ai` | `llm-evals` | Build evaluation suites for LLM applications: golden datasets, metrics, LLM-as-judge, regression gates, and CI integration. Use for trustworthy model behavior. |
| `ai` | `llm-finetuning` | Prepare and evaluate supervised LLM fine-tuning with conversational data, Hugging Face TRL and LoRA or QLoRA. Use for task-specific model adaptation. |
| `ai` | `llm-guardrails` | Add safety guardrails to LLM apps: prompt injection defense, content filtering, PII protection, policy enforcement, and red-teaming. Use for safe production AI. |
| `ai` | `margins` | Integrate and evaluate caller-side agent optimization without rewriting native cache prefixes; use for context budgets, recoverable logs, tool loops and paired usage measurement. |
| `ai` | `mcp-servers` | Build and test a local MCP server, separating tools, resources and transport from any remote deployment. |
| `ai` | `mlops` | Operate machine learning in production: experiment tracking, pipelines, model registry, serving, monitoring, and CI/CD for ML. Use for ML lifecycle. |
| `ai` | `multi-agent-orchestration` | Route independent tasks to bounded workers with typed handoffs and explicit partial failures. |
| `ai` | `prompt-caching` | Optimize LLM cost and latency with prompt caching: cacheable prefixes, provider-specific settings, context layout, and cache-aware prompting. Use for high-volume apps. |
| `ai` | `prompt-engineering` | Design effective prompts for LLMs: role framing, structured output, chain-of-thought, few-shot, and evaluation. Use to get reliable model behavior. |
| `ai` | `rag-pipeline` | Build retrieval-augmented generation pipelines: chunking, embeddings, vector search, hybrid retrieval, and citation. Use for grounded LLM answers over your data. |
| `ai` | `structured-output` | Force LLMs to emit valid, schema-constrained structured output: JSON modes, function calling, JSON Schema validation, and error recovery. Use for reliable data extraction. |
| `backend` | `deno-runtime` | Build secure TypeScript apps with Deno: least-privilege permissions, web-standard APIs, zero-config tooling, and standalone binaries via deno compile. Use for server-side JS without Node. |
| `backend` | `django` | Build tested Django HTTP endpoints with explicit input validation, JSON responses, and reproducible boundary tests. Use for Django web backends. |
| `backend` | `dotnet` | Build and test ASP.NET Core Minimal APIs with explicit HTTP responses. Use for .NET backend services. |
| `backend` | `express` | Build tested Express 5 HTTP endpoints with explicit validation, routing, and local JSON contract tests. Use for Node.js backend APIs. |
| `backend` | `fastapi` | Build and test a typed FastAPI contract with strict requests, filtered responses, and explicit HTTP status codes. |
| `backend` | `go-rest-api` | Build and test Go net/http JSON endpoints with method routing, bounded input, and deterministic HTTP contract tests. |
| `backend` | `graphql` | Design and implement GraphQL APIs: schemas, resolvers, queries, mutations, subscriptions, and N+1 avoidance. Use for flexible client-driven APIs. |
| `backend` | `grpc` | Build and verify typed gRPC services with Python and protobuf, including unary calls, server streaming, and status errors. |
| `backend` | `idempotency-keys` | Make retried writes safe with idempotency keys: request fingerprinting, stored responses, 409 in-flight and 422 reuse conflicts, 24-hour TTL and a key store with fresh, replay and conflict outcomes. |
| `backend` | `laravel` | Build Laravel web backends with explicit JSON routes, validation, and HTTP contract checks. Use for PHP services. |
| `backend` | `nestjs` | Build Node.js server-side applications with NestJS: modules, dependency injection, decorators, and API layers. |
| `backend` | `rate-limiting` | Design fair API rate limits: token bucket and sliding-window algorithms, identity-based keys, atomic shared counters, 429 with accurate Retry-After and client retry guidance. |
| `backend` | `rest-api-design` | Design and validate a complete OpenAPI contract for resource creation, lookup, and predictable errors. |
| `backend` | `rust-tokio` | Build and test bounded async Rust tasks with Tokio channels, explicit shutdown, and cancellation semantics. |
| `backend` | `spring-boot` | Build and check Spring Boot HTTP endpoints with explicit status codes and isolated JVM examples. Use for Java web backends. |
| `backend` | `webhooks` | Deliver and verify webhooks safely: HMAC signatures with timestamp tolerance, rotatable secrets, idempotent receivers, retry policy with full jitter and a dead-letter path. |
| `backend` | `websockets` | Build bounded WebSocket message handling with ws and verify echo, rejection, reconnect, and cleanup through a local real connection. |
| `blockchain` | `merkle-proofs` | Build Merkle trees and verify inclusion proofs: domain-separated leaf and node hashing, sorted-pair proofs any verifier can check, trusted roots, odd-node promotion and on-chain allowlist verification. |
| `blockchain` | `zk-proofs` | Use audited proof systems to verify a precisely specified statement without revealing all inputs. This toy Groth16 puzzle runs completely locally after installing dependencies. |
| `communications` | `humanize-copy-pro` | Edit stiff product, engineering or release copy into a voice that fits the reader, without changing source facts or claiming to detect authorship. |
| `communications` | `no-slop-writing` | Use an evidence-focused editing pass on RFCs, PRDs, release notes and reviews where readers must distinguish an observation from a target or open question. |
| `communications` | `plain-language` | Edit procedures and product copy into plain language with a deterministic linter for sentence length, passive voice, nominalizations, vague words and ambiguous requirements. |
| `data` | `airflow` | Build Apache Airflow 3 DAGs with TaskFlow, explicit data intervals, and safe retries. Use for scheduled workflows and reproducible partition replays. |
| `data` | `apache-spark` | Build and verify Apache Spark DataFrame transformations. Includes a runnable local PySpark fixture for joins, grain, and query plans. |
| `data` | `data-quality-gates` | Gate a dataset with runnable data-quality checks: schema and types, uniqueness, allowed values, ranges, referential integrity and freshness, with row-level findings. |
| `data` | `data-visualization` | Create accessible static Matplotlib charts and standalone Plotly HTML. Use for honest, reproducible reporting and chart selection. |
| `data` | `dbt` | Build and test SQL transformations with dbt. Includes an offline DuckDB walkthrough for incremental updates, seed tests, and rerun validation. |
| `data` | `elasticsearch` | Define Elasticsearch mappings and verify text search plus exact filters. Includes a secure loopback lab with TLS, a scoped role, and a known result. |
| `data` | `geojson-qc` | Validate GeoJSON against RFC 7946 before it reaches a map or spatial database: object and feature structure, positions and ranges, ring closure, right-hand-rule winding, bbox and legacy crs with a zero-dependency linter. |
| `data` | `pandas` | Validate joins and compute exact tabular totals without multiplying rows in pandas. |
| `data` | `sql-querying` | Build and verify SQLite joins and aggregates without multiplying independent facts. |
| `database` | `clickhouse` | Use ClickHouse for read-heavy OLAP over large append-oriented fact tables. Do not substitute it for a transactional ledger or request-time row updates. |
| `database` | `mongodb` | Use MongoDB when aggregates are naturally documents and the access patterns justify embedding. Use references for unbounded or independently updated relations. |
| `database` | `mysql` | Use MySQL/InnoDB for relational workloads with transactions, indexed reads and database-enforced constraints. This recipe targets the MySQL 8.4 LTS line, not MariaDB. |
| `database` | `postgresql` | Use PostgreSQL for relational data with integrity constraints, cross-table transactions and richer querying. The exercise needs no extensions. |
| `database` | `prisma-orm` | Use Prisma ORM when the generated client, typed queries and migration history fit a TypeScript app. Keep parameterized SQL available for operations the ORM cannot express efficiently. |
| `database` | `query-plans` | Read query plans and fix slow queries: full scans, missing or covering indexes, non-sargable predicates, sort spills, keyset pagination and N+1 patterns checked on SQLite. |
| `database` | `redis` | Design Redis caches with atomic expiry, invalidation, and a verified local lab. Use for cache hits, TTLs, and eviction decisions. |
| `database` | `schema-migrations` | Ship database schema migrations safely with expand/contract phases, a recorded version table, batched backfills and a rollback drill that runs on SQLite. |
| `database` | `sqlite` | Use SQLite for embedded relational storage: schema, WAL mode, transactions, indexing, and performance. Use for local and mobile data layers. |
| `database` | `vector-databases` | Use vector retrieval for semantic matching when a lexical or exact lookup baseline cannot meet your relevance goals. Use the simplest approach that meets measured recall and latency. |
| `design` | `dark-mode-tokens` | Design a real dark theme with semantic color tokens, contrast-verified pairs in both modes and predictable theme switching. |
| `design` | `design-reference-stack` | Route design work through reference galleries and external agent skills: what to borrow, what to replace, and which checker to run before calling the interface done. |
| `design` | `design-spec-md` | Write verifiable Markdown design handoffs with scenarios, states, tokens, and accessibility acceptance criteria. |
| `design` | `design-taste-direction` | Develop a distinct visual direction from a real product interaction, then check layout, contrast, and keyboard using a working specimen. |
| `design` | `diagram-as-code` | Write and render small Mermaid workflow and sequence diagrams with reproducible local validation. |
| `design` | `form-ux-audit` | Audit and rebuild a web form so labels, validation timing, errors, autofill tokens and pending states work with a keyboard and a screen reader. |
| `design` | `interface-motion` | Design interface motion with intent: duration and easing tokens, transform-origin, interruptible transitions and a reduced-motion path. |
| `design` | `landing-page-pro` | Design landing pages around a clear offer, verifiable evidence, usable actions, and measurable hypotheses. |
| `design` | `typography-scale` | Build a fluid type scale with verified sizes, readable measure, safe wrapping and steady font loading. |
| `design` | `ui-polish-audit` | Audit visual hierarchy, alignment, stable sizing, focus, and UI states with reproducible browser checks. |
| `design` | `ui-states-audit` | Audit a data-bearing UI region for missing loading, empty, error, offline and long-content states, and ship a state matrix with a runnable specimen. |
| `design` | `ui-ux-system-pro` | Build a token-driven UI system with measurable color pairs, responsive sizing, and states that match component behavior. |
| `desktop` | `electron` | Build a local Electron window with isolated rendering and one narrow read-only IPC function. |
| `devops` | `ai-gpu-infra-llmops` | Deploys and scales production AI/LLM and GPU infrastructure in Kubernetes using NVIDIA GPU Operator, DRA/MIG, vLLM tensor parallelism, KEDA scale-to-zero, Karpenter GPU nodes, Envoy AI Gateway, and LiteLLM. Use for self-hosted LLM serving and token cost governance. |
| `devops` | `ansible` | Automate infrastructure with Ansible: playbooks, roles, inventory, modules, and idempotency. Use for config management and provisioning. |
| `devops` | `argocd` | Deploy applications on Kubernetes with Argo CD: GitOps, applications, sync policies, health checks, and rollbacks. Use for declarative deployments. |
| `devops` | `aws-lambda` | Builds and deploys serverless functions with AWS Lambda, API Gateway, and SAM/CDK. Use for event-driven architectures. |
| `devops` | `ci-cd-gitops-iac` | Builds secure CI/CD pipelines (GitHub Actions, GitLab CI, Dagger Go SDK, rootless BuildKit/Kaniko), OIDC tokenless cloud auth, OpenTofu/Terraform with Terragrunt, Supply Chain security (SBOM, Cosign, Kyverno), and ArgoCD GitOps with Canary rollouts. Use for end-to-end delivery automation. |
| `devops` | `cloud-native-ai` | Design Kubernetes inference serving and validate a minimal deployment and readiness contract before benchmarking models or GPUs. |
| `devops` | `devops-sre-portal-architect` | Design an evidence-driven bilingual DevOps/SRE curriculum and validate stage IDs, prerequisite order and assessment requirements. |
| `devops` | `docker` | Build and verify small least-privilege Docker images for predictable local and release behavior. |
| `devops` | `github-actions` | Design and statically validate least-privilege GitHub Actions workflows; replay harmless steps locally before remote CI. |
| `devops` | `gitlab-ci` | Write minimal GitLab jobs and distinguish runner execution, CI Lint, caches and artifacts. |
| `devops` | `istio` | Configure Istio routing and verify that canary routes refer to the expected Service and DestinationRule subsets. |
| `devops` | `jenkins` | Use Declarative Jenkins stages with bounded jobs and intentionally archived artifacts. |
| `devops` | `k8s-baremetal-multicluster` | Plan bare-metal and multi-cluster Kubernetes address space, Service IP allocation, routing, and migration checks. |
| `devops` | `kafka` | Review Kafka partition ordering, producer delivery, consumer offsets, and durability contracts. |
| `devops` | `kubernetes` | Deploy and review Kubernetes workloads with explicit probe, selector, resource, and staging checks. |
| `devops` | `linux-ebpf-troubleshooting` | Diagnose Linux workload contention with PSI, scoped read-only metrics, and approved eBPF observability. |
| `devops` | `loki` | Plan Grafana Loki stream labels, collect with supported agents, and design bounded LogQL queries. |
| `devops` | `nginx` | Configure and verify an Nginx HTTP reverse proxy, including upstream health, timeouts and trusted headers. |
| `devops` | `observability-llm` | LLM observability with Langfuse/LangSmith |
| `devops` | `observability-sre-highload` | Implements full-stack Observability (VictoriaMetrics, Loki, Vector, OpenTelemetry, Beyla eBPF, Pyroscope), SRE SLI/SLO/Error Budgets, and Highload Stateful clusters (CloudNativePG, Kafka KRaft Strimzi, ClickHouse Keeper). Use for resilient high-throughput production systems. |
| `devops` | `platform-engineering` | Platform engineering with Backstage/Port |
| `devops` | `prometheus-grafana` | Set up monitoring with Prometheus and Grafana: metrics, exporters, alerting rules, dashboards, and SLO tracking. Use for observability. |
| `devops` | `serverless-ai` | Serverless AI inference (Cloudflare Workers, Lambda) |
| `devops` | `sre-slos` | Define reliability with SRE practices: SLIs, SLOs, error budgets, and data-driven deploy decisions. Use for balancing features with reliability. |
| `devops` | `terraform` | Provision infrastructure as code with Terraform: resources, modules, state, workspaces, and remote backends. Use for cloud resource management. |
| `education` | `ai-coder-career-architect` | Build an engineering portfolio and evidence-backed resume; rehearse system-design tradeoffs without invented claims. |
| `education` | `explain-anything` | Teach a technical concept with a concrete trace, a runnable invariant, and transfer questions. |
| `education` | `spaced-repetition` | Schedule reviews with the SM-2 algorithm: ease factor, growing intervals, lapse handling, honest grading and a deterministic review plan checked by a small scheduler. |
| `embedded` | `firmware-image-formats` | Check Intel HEX and Motorola S-record firmware images before flashing: record checksums, extended addressing, entry points, overlapping data, region maps and termination records with a zero-dependency linter. |
| `embedded` | `rust-embedded` | Use a no_std library and hardware abstraction when separating small device logic from board-specific startup, clocks, pins and timers. |
| `engineering` | `adr` | Write and lint architecture decision records: numbered files, status lifecycle, supersession links, required sections and dates checked by a validator. |
| `engineering` | `ai-testing` | Review AI-assisted test proposals against independent expectations and deliberate local regressions. |
| `engineering` | `claude-code-commands` | Use verified Claude Code shell flags, session commands, and an explicitly invoked read-only skill. |
| `engineering` | `clean-architecture` | Structure codebases with clean architecture: layers, dependency rule, use cases, ports and adapters. Use for maintainable large codebases. |
| `engineering` | `code-review` | Review a diff against its behavior using prioritized, evidence-based findings and local regression checks. |
| `engineering` | `git-workflow` | Use Git effectively: branching, commits, rebase vs merge, history hygiene, conflict resolution, and collaboration workflows. Use for any git-based project. |
| `engineering` | `release-versioning` | Version releases with SemVer from Conventional Commits: parse commit subjects, choose the bump, generate a user-facing changelog and refuse breaking changes without a major bump. |
| `engineering` | `system-design` | Design scalable systems: requirements, architecture, data models, trade-offs, and scaling strategies. Use for architecture and interviews. |
| `engineering` | `test-driven-development` | Drive a behavior change with a red-green-refactor loop and a reproducible boundary regression. |
| `finance` | `algorithmic-trading` | Build algorithmic trading systems: backtesting, strategy design, order execution, risk management, and market data pipelines. Use for quantitative finance. |
| `finance` | `loan-amortization` | Build a fixed-rate loan amortization schedule with exact Decimal cents: annuity payment, monthly interest and principal split, final-payment adjustment, extra payments and interest saved. |
| `finance` | `risk-modeling` | Build financial risk models: VaR, CVaR, Monte Carlo simulation, stress testing, and portfolio risk decomposition. Use for quantitative risk management. |
| `frontend` | `angular` | Build Angular apps with components, signals, services, dependency injection, and testing. Use for structured frontends. |
| `frontend` | `astro` | Build content-focused websites with Astro: islands architecture, content collections, static generation, and integrations. Use for fast content sites. |
| `frontend` | `bun-runtime` | Run JavaScript/TypeScript with Bun: fast installs and builds, hot reload, built-in SQLite, fetch, and WebSocket. Use for all-in-one JS tooling. |
| `frontend` | `catalog-photo-mapper` | Checks local catalog image mappings for missing files, decode errors, invalid SKUs and exact cross-brand or cross-category reuse; guides a reviewed, deterministic synchronization. |
| `frontend` | `i18n-audit` | Audit localization message catalogs for key parity across locales, placeholder and plural-category mismatches, plural shape errors and extra keys before translations ship. |
| `frontend` | `modern-css` | Use modern CSS: layout (grid/flex), custom properties, container queries, cascade layers, and responsive design. Use for maintainable styling. |
| `frontend` | `nextjs` | Build and verify Next.js App Router pages and typed Route Handlers. |
| `frontend` | `react-19` | Build and validate accessible interactive React 19 form Actions. |
| `frontend` | `svelte` | Build reactive UIs with Svelte 5: runes, stores, components, and transitions. Use for efficient interactive frontends. |
| `frontend` | `tailwind-v4` | Style with Tailwind CSS v4: smaller config, container queries, 3D transforms, and the v3 upgrade path. Use for utility-first responsive UIs. |
| `frontend` | `typescript` | Model JavaScript data with strict TypeScript and validate runtime input before narrowing. |
| `frontend` | `vibe-seo-audit` | Audits initial HTML, indexability signals, Open Graph and local performance workflows without promising search indexing or ranking. |
| `frontend` | `vibe-shop-normalizer` | Cleans up storefront markup and measures layout regressions with responsive, accessible product cards; avoids blanket zero-CLS guarantees. |
| `frontend` | `vue` | Build reactive user interfaces with Vue 3: Composition API, reactivity, components, state, and tooling. Use for any Vue-based UI work. |
| `frontend` | `web-performance` | Set Core Web Vitals budgets and audit a page for render-blocking scripts, unstable layout, lazy-loading mistakes, font preloads and third-party weight. |
| `gamedev` | `game-physics` | Use fixed-step simulation for puzzle games, platformers and other games where motion and collision should not depend on render cadence. |
| `gamedev` | `save-systems` | Save player progress safely: a versioned envelope with checksums, atomic writes, forward-only schema migrations, recovery from corrupted saves and honest limits against cheating. |
| `gamedev` | `unity-ecs` | Use Unity Entities when profiling shows a repeated data-driven workload where a compact component layout and batch processing are useful. |
| `healthcare` | `hipaa-compliance` | Implement HIPAA compliance in healthcare software: PHI protection, access controls, audit logging, encryption, and breach notification. Use for health IT security. |
| `healthcare` | `hl7-fhir` | Build healthcare integrations with HL7 FHIR: resources, operations, SMART on FHIR apps, and clinical data exchange. Use for health IT interoperability. |
| `media` | `caption-qc` | Quality-check SRT captions before publishing: cue numbering, timing syntax, overlaps, min and max duration, 42-character lines, two-line limit and 20 cps reading speed with a zero-dependency linter. |
| `media` | `cinetic-studio` | Direct, score and verify launch films, feature demos and motion graphics from code with the Cinetic Studio toolkit, bundled references and local Python tools. |
| `media` | `frontend-slides-code` | Build a self-contained keyboard-ready HTML deck with working navigation and print layout. |
| `mobile` | `app-store-compliance` | Audit iOS and Android release settings before store submission: manifest flags, exported components, cleartext traffic, backup rules, App Transport Security and usage descriptions. |
| `mobile` | `expo-rn` | Build a small Expo screen and distinguish pure logic checks, development builds, and compatible over-the-air updates. |
| `mobile` | `flutter` | Build a bounded Flutter counter and distinguish pure Dart from widget and device testing. |
| `mobile` | `kotlin-android` | Build a bounded counter in Jetpack Compose; separate JVM checks, APK builds, and Android device validation. |
| `mobile` | `swift-ios` | Build a small stateful SwiftUI screen and separate pure Swift tests from iOS simulator checks. |
| `qa` | `accessibility-audit` | Audit a page against WCAG 2.2 AA with static checks, a manual keyboard and zoom pass, and a findings table that separates verified barriers from guesses. |
| `qa` | `browser-automation` | Verify browser UI with Playwright: accessible locators, explicit assertions, controlled network fixtures, and CI. |
| `qa` | `jest` | Write reliable JavaScript tests with Jest: unit tests, mocking, snapshots, coverage, and CI integration. Use for JS/TS testing. |
| `qa` | `load-testing` | Model load tests honestly: open versus closed workload models, nearest-rank percentiles from raw samples, error budgets and SLO thresholds checked by a report script. |
| `qa` | `mutation-testing` | Measure test quality by mutating source code: run a dependency-free mutation harness, triage survived mutants and raise the mutation score. |
| `qa` | `pytest` | Test observable Python behavior with pytest: boundary cases, isolated fixtures, async results, and mocked dependencies. Start with examples that run without a service. |
| `security` | `api-security` | Harden APIs with explicit authorization, bounded input and resource use, and observable policy decisions. |
| `security` | `oauth2-jwt` | Use an established identity provider and verify the API access-token contract locally with a maintained library. |
| `security` | `owasp-web-security` | Use OWASP Top 10:2025 for risk awareness and trace concrete defensive controls to verification evidence. |
| `security` | `secrets-management` | Handle credentials with scoped identities, verifiable rotation, and redaction-aware configuration. |
| `security` | `security-headers` | Audit HTTP response headers and Content Security Policy for a site: required headers, a restrictive CSP, CORS and cookie flags, with a repeatable header checker. |
| `security` | `supply-chain` | Harden the dependency and build supply chain: pinned hashes, lockfiles, immutable CI actions, SBOM and provenance, checked by a requirements auditor. |
| `security` | `threat-modeling` | Build and lint a STRIDE threat model: assets, trust boundaries, threats with concrete mitigations or accepted risks with review dates, checked before sign-off. |

## SDK

[In the Margins SDK and CLI](docs/margins/README.md) · [Four-arm benchmark / Бенчмарк](docs/MARGINS-BENCHMARK.md)

### Python

```python
from claude_skills.catalog import CatalogBuilder
from claude_skills.validator import ValidationPipeline
from claude_skills.quality import QualityAnalyzer

catalog = CatalogBuilder().build_catalog()
print(f"{catalog.metadata.total_skills} skills, {catalog.metadata.total_ru} RU")

pipeline = ValidationPipeline(Path(".claude/skills"))
report = pipeline.report(pipeline.run_all())
print(f"Errors: {report['errors']}, Warnings: {report['warnings']}")
```

### CLI

Commands: `stats`, `search`, `validate`, `quality`, `catalog`.

```bash
agent-skills search <query>      # Search by name, description, tags
agent-skills validate --json out.json
agent-skills quality --json out.json
agent-skills catalog             # Rebuild catalog JSON
agent-skills stats               # Library statistics
```

### GitHub Action

Validate, score, and catalog skills in your own repo with the
[Claude Skills Action](action.yml):

```yaml
name: Validate skills
on:
  pull_request:

jobs:
  validate:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: ssrjkk/agent-skills@v4.1.1
        with:
          command: validate      # validate | quality | catalog | stats
          target: .claude/skills # path to skills directory
          output: skills_catalog.json
```

## Quality Pipeline

Every skill is scored on 5 dimensions:

| Dimension | Weight | What it measures |
|-----------|--------|-----------------|
| Completeness | 25% | Section coverage (Quick Start, Validation, etc.) |
| Depth | 25% | Content length & substance |
| Example structure | 20% | Fenced-code presence, not executed behavior |
| Freshness | 15% | Recency of last update |
| Bilingual structure | 15% | Russian companion and section parity, not translation quality |

## Domains (20)
`ai` · `backend` · `blockchain` · `communications` · `data` · `database` ·
`design` · `desktop` · `devops` · `education` · `embedded` · `engineering` ·
`finance` · `frontend` · `gamedev` · `healthcare` · `media` · `mobile` ·
`qa` · `security`

## Author

Made and maintained by [ssrjkk](https://github.com/ssrjkk).

## For Contributors

See [CONTRIBUTING.md](CONTRIBUTING.md). Quick checklist:
- [ ] `SKILL.md` has frontmatter with name, description, category, tags, models, version
- [ ] `SKILL.ru.md` is a **real translation** (not auto-generated)
- [ ] Code examples compile and run
- [ ] `SKILL.md` passes `scripts/check_agent_interop.py` (portable to all agents)
- [ ] `make test` passes
- [ ] `make lint` passes

## Development

```bash
pip install -e ".[dev]"   # ruff, mypy, pytest
make all                  # lint → typecheck → test → validate → catalog → docs
```

Optional, recommended for contributors:

```bash
pip install pre-commit && pre-commit install   # ruff + mypy + validate on every commit
```

Layout: `.claude/skills/{domain}/{skill}/SKILL.md` (skills) · `roadmaps/<slug>.json`
(standalone IT maps, schema: `roadmaps.schema.json`) · `src/claude_skills/` (SDK +
CLI) · `scripts/` (CI helpers) · `docs/` (generated site, do not hand-edit).

## Links

- [Live Catalog Site](https://ssrjkk.github.io/agent-skills/)
- [Learning Library](https://ssrjkk.github.io/agent-skills/academy/library.html) · [Русская версия](https://ssrjkk.github.io/agent-skills/academy/library.ru.html)
- [Registry JSON](https://ssrjkk.github.io/agent-skills/skills_catalog.json)
- [Telegram Bot](https://t.me/ssrjkk_bot)
- [Architecture Guide](docs/ARCHITECTURE.md)
- [Release Notes](docs/RELEASE_NOTES_v4.0.md)
- [Roadmap](ROADMAP.md)
- [Issue Tracker](https://github.com/ssrjkk/agent-skills/issues)
- [IT Roadmaps](https://ssrjkk.github.io/agent-skills/roadmaps.html) (all 20 maps live — EN + RU)
- [Guides](https://ssrjkk.github.io/agent-skills/guides.html)

## Why this library

- **Evidence you can inspect** — the [verification log](https://ssrjkk.github.io/agent-skills/academy/library.html#verification) separates content review from executed examples. A structure score does not establish that an example ran.
- **Agent Skills format** — the same `SKILL.md` convention native to
  Claude Code and supported by OpenCode, Cursor, Windsurf, and others. No
  global configuration is modified by the portable exporter.
- **Bilingual (EN + RU)** — English and Russian sources are available for every skill.
- **Agent compatibility** — use the published [compatibility notes](.claude/MODELS.md); support depends on the client, model and enabled tools.
- **Quality enforced in CI** — validation, quality scoring, anti-pattern
  detection, cross-agent interop checks, and a minimum coverage gate. What you see in
  `main` is what passes the bar.
- **SDK + CLI + GitHub Action** — validate, score, catalog and search any
  skills library programmatically.

## Supported agents & models

The `SKILL.md` format is a shared convention. Skills work with agents that implement the Agent Skills spec, across model providers:

  
  
  
  
  
  
  

## Legacy Version

The original v1.0 library (10,000+ auto-generated skills) is archived under
the `v1.0-legacy` tag — v3.1 is a complete rewrite focused on quality:

```bash
git checkout v1.0-legacy
```

## License

MIT.
