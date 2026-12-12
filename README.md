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
| Total skills | **121** |
| Russian translations | **121 (100%)** |
| Domains | **20** |
| Quality gate | **90% minimum automated structure score per skill** ([CI](https://github.com/ssrjkk/agent-skills/actions/workflows/validate.yml)) |
| Test coverage | **93%** (CI gate: `--cov-fail-under=90`) |
| License | MIT |

Only skills that pass validation without errors are
kept on `main` — the catalog is rebuilt and re-verified on every change.

## Skills by domain

| Domain | Skill | Description |
|--------|-------|-------------|
| `ai` | `agent-development` | Build reliable LLM agents and agentic workflows: tool use, memory, loops, guardrails, and evaluation. Use for autonomous AI systems. |
| `ai` | `context-engineering` | Curate LLM context windows for quality and cost: system prompts, compaction, just-in-time retrieval, progressive disclosure, and token budgets. Use for effective agent context. |
| `ai` | `embeddings` | Work with text embeddings: model selection, vectorization, similarity, clustering, and caching for search and retrieval. Use for semantic representation of text. |
| `ai` | `few-shot-learning` | Designs and curates few-shot examples to guide LLM behavior, including example selection, formatting, and ordering. Use for task specification without fine-tuning. |
| `ai` | `function-calling` | Implement LLM function/tool calling: schemas, multi-call handling, validation, error recovery, and structured execution. Use for agent tool use. |
| `ai` | `llm-evals` | Build evaluation suites for LLM applications: golden datasets, metrics, LLM-as-judge, regression gates, and CI integration. Use for trustworthy model behavior. |
| `ai` | `llm-finetuning` | Fine-tunes open-source LLMs (Llama, Mistral, Qwen) using LoRA/QLoRA with HuggingFace and Unsloth. Use for domain-specific model adaptation. |
| `ai` | `llm-guardrails` | Add safety guardrails to LLM apps: prompt injection defense, content filtering, PII protection, policy enforcement, and red-teaming. Use for safe production AI. |
| `ai` | `margins` | Integrate and evaluate caller-side agent optimization without rewriting native cache prefixes; use for context budgets, recoverable logs, tool loops and paired usage measurement. |
| `ai` | `mcp-servers` | Build Model Context Protocol servers and clients: tools, resources, prompts, transport, and secure agent integration. Use for connecting agents to external systems. |
| `ai` | `mlops` | Operate machine learning in production: experiment tracking, pipelines, model registry, serving, monitoring, and CI/CD for ML. Use for ML lifecycle. |
| `ai` | `multi-agent-orchestration` | Design and run multi-agent systems: orchestrator-worker, routing, handoffs, shared state, and coordination patterns. Use for complex agent teams. |
| `ai` | `prompt-caching` | Optimize LLM cost and latency with prompt caching: cacheable prefixes, provider-specific settings, context layout, and cache-aware prompting. Use for high-volume apps. |
| `ai` | `prompt-engineering` | Design effective prompts for LLMs: role framing, structured output, chain-of-thought, few-shot, and evaluation. Use to get reliable model behavior. |
| `ai` | `rag-pipeline` | Build retrieval-augmented generation pipelines: chunking, embeddings, vector search, hybrid retrieval, and citation. Use for grounded LLM answers over your data. |
| `ai` | `structured-output` | Force LLMs to emit valid, schema-constrained structured output: JSON modes, function calling, JSON Schema validation, and error recovery. Use for reliable data extraction. |
| `backend` | `deno-runtime` | Build secure TypeScript apps with Deno: least-privilege permissions, web-standard APIs, zero-config tooling, and standalone binaries via deno compile. Use for server-side JS without Node. |
| `backend` | `django` | Build secure web applications with Django: models, views, ORM, admin, auth, REST APIs, and deployment. Use for Python web backends. |
| `backend` | `dotnet` | Build .NET backends with ASP.NET Core: minimal APIs, EF Core, dependency injection, middleware, and testing. Use for C# services. |
| `backend` | `express` | Build Node.js web APIs with Express: routing, middleware, error handling, validation, and production hardening. Use for Node backends. |
| `backend` | `fastapi` | Build high-performance Python APIs with FastAPI: routing, Pydantic validation, async, dependency injection, OpenAPI, and testing. Use for any Python backend. |
| `backend` | `go-rest-api` | Build production REST APIs in Go with the standard library or Gin, including routing, middleware, JSON handling, and testing. Use for performant backends. |
| `backend` | `graphql` | Design and implement GraphQL APIs: schemas, resolvers, queries, mutations, subscriptions, and N+1 avoidance. Use for flexible client-driven APIs. |
| `backend` | `grpc` | Build high-performance services with gRPC: protobuf schemas, unary/streaming RPCs, interceptors, and error handling. Use for inter-service communication. |
| `backend` | `laravel` | Build PHP web applications with Laravel: routing, Eloquent ORM, Blade, migrations, validation, and deployment. Use for PHP backends. |
| `backend` | `nestjs` | Build Node.js server-side applications with NestJS: modules, dependency injection, decorators, and API layers. |
| `backend` | `rest-api-design` | Design consistent REST APIs: resource modeling, status codes, pagination, versioning, error contracts, and documentation. Use for any API design task. |
| `backend` | `rust-tokio` | Build async Rust services with Tokio: high-throughput networking, tasks, channels, timers, and testing. Use for chat, proxies, streaming, and data pipelines. |
| `backend` | `spring-boot` | Build production Java/Kotlin backends with Spring Boot: REST controllers, dependency injection, data access, security, and testing. Use for JVM services. |
| `backend` | `websockets` | Build real-time features with WebSockets: connection lifecycle, protocols, backpressure, scaling, and reconnection. Use for live updates and chat. |
| `blockchain` | `zk-proofs` | Develop zero-knowledge proofs: private voting and identity, zk-rollups, verifiable computation, and compliance without exposing data. Use for privacy-preserving apps. |
| `communications` | `humanize-copy-pro` | Rewrites stiff, robotic AI-generated text into natural, rhythmic, concrete human copywriting in English and Russian. Use for technical articles, product pages, documentation, release notes, and developer communications. |
| `communications` | `no-slop-writing` | Eliminates AI slop, corporate buzzwords, filler transitions, and ungrounded claims from technical documents, PRDs, and agent outputs. Use as a strict quality gate for high-density engineering and product writing. |
| `data` | `airflow` | Orchestrate data pipelines with Apache Airflow: DAGs, tasks, dependencies, sensors, and retries. Use for scheduled workflows. |
| `data` | `apache-spark` | Process large-scale data with Apache Spark: DataFrames, SQL, joins, partitioning, and optimization. Use for big data and ETL. |
| `data` | `data-visualization` | Create clear data visualizations with Matplotlib, Plotly, and Altair: chart selection, design, interactivity, and dashboards. Use for communicating data. |
| `data` | `dbt` | Build analytics engineering workflows with dbt: models, tests, sources, macros, and documentation. Use for transform-layer data pipelines. |
| `data` | `elasticsearch` | Design and operate Elasticsearch: mappings, indexing, queries, aggregations, and cluster tuning. Use for search and log analytics. |
| `data` | `pandas` | Analyze and transform tabular data with pandas: dataframes, cleaning, aggregation, joins, and time series. Use for any data analysis or ETL task. |
| `data` | `sql-querying` | Write correct and efficient SQL: joins, aggregations, window functions, CTEs, and query optimization. Use for any relational data access. |
| `database` | `clickhouse` | Design and operate ClickHouse for OLAP analytics: columnar tables, engines, aggregations, partitioning, and performance. Use for analytics workloads. |
| `database` | `mongodb` | Design and operate MongoDB: document modeling, queries, indexes, aggregation, replication, and sharding. Use for flexible NoSQL data. |
| `database` | `mysql` | Design and operate MySQL: schema, InnoDB tuning, indexing, transactions, replication, and query optimization. Use for relational workloads. |
| `database` | `postgresql` | Design and operate PostgreSQL databases: schema design, indexing, query optimization, transactions, and migrations. Use for any relational data layer. |
| `database` | `prisma-orm` | Models databases and writes type-safe queries with Prisma ORM. Use for modern Node.js/TypeScript database access. |
| `database` | `redis` | Use Redis for caching, sessions, queues, rate limiting, and pub/sub: data structures, persistence, eviction, and clustering. Use for any high-performance data layer. |
| `database` | `sqlite` | Use SQLite for embedded relational storage: schema, WAL mode, transactions, indexing, and performance. Use for local and mobile data layers. |
| `database` | `vector-databases` | Design and operate vector databases for semantic search and RAG: embeddings, indexes (HNSW), filtering, hybrid search, and scaling. Use for AI retrieval. |
| `design` | `design-spec-md` | Write precise Markdown design specs: requirements, tokens, states, a11y, responsive. Use to make agents understand design exactly. |
| `design` | `design-taste-direction` | Applies intentional art direction, anti-template visual concepts, curated typographic pairings, and domain-specific color palettes to web interfaces. Use when moving beyond generic AI-generated layouts into distinctive brand experiences. |
| `design` | `diagram-as-code` | Visualize workflows, architecture and business processes as Mermaid/C4/PlantUML with validation. Use for any diagram. |
| `design` | `landing-page-pro` | Design high-converting landing pages end to end: batched intake, page structure, layout choice, conversion copywriting, SEO/AEO, plus a strict visual token system for type, spacing, radius, motion and states. Use for any marketing page, hero, or product section. |
| `design` | `ui-polish-audit` | Audits and refines existing UI layouts for optical alignment, baseline consistency, visual hierarchy, tabular numbers, and micro-interaction polish. Use when upgrading rough prototypes into production-grade interfaces. |
| `design` | `ui-ux-system-pro` | Designs token-driven UI/UX systems with fluid typographic scales, 8px spatial grids, WCAG AA/AAA perceptual contrast, and complete interactive component states. Use for building cohesive design systems, dashboards, and web applications. |
| `desktop` | `electron` | Builds cross-platform desktop applications with Electron, React, and IPC communication. Use for native desktop apps with web tech. |
| `devops` | `ai-gpu-infra-llmops` | Deploys and scales production AI/LLM and GPU infrastructure in Kubernetes using NVIDIA GPU Operator, DRA/MIG, vLLM tensor parallelism, KEDA scale-to-zero, Karpenter GPU nodes, Envoy AI Gateway, and LiteLLM. Use for self-hosted LLM serving and token cost governance. |
| `devops` | `ansible` | Automate infrastructure with Ansible: playbooks, roles, inventory, modules, and idempotency. Use for config management and provisioning. |
| `devops` | `argocd` | Deploy applications on Kubernetes with Argo CD: GitOps, applications, sync policies, health checks, and rollbacks. Use for declarative deployments. |
| `devops` | `aws-lambda` | Builds and deploys serverless functions with AWS Lambda, API Gateway, and SAM/CDK. Use for event-driven architectures. |
| `devops` | `ci-cd-gitops-iac` | Builds secure CI/CD pipelines (GitHub Actions, GitLab CI, Dagger Go SDK, rootless BuildKit/Kaniko), OIDC tokenless cloud auth, OpenTofu/Terraform with Terragrunt, Supply Chain security (SBOM, Cosign, Kyverno), and ArgoCD GitOps with Canary rollouts. Use for end-to-end delivery automation. |
| `devops` | `cloud-native-ai` | Run production AI on cloud-native stacks: HA serving, multi-model infrastructure, ML canary deploys, and GPU scheduling. Use for ML platforms. |
| `devops` | `devops-sre-portal-architect` | Designs and generates 2026-2027 DevOps, SRE, Platform Engineering, and AI/GPU infrastructure roadmaps, production Kubernetes/bare-metal manifests, chaos troubleshooting labs, and AI-Coder learning-to-career portal modules. Use for curriculum design, platform blueprints, and SRE competency matrices. |
| `devops` | `docker` | Containerize applications with Docker: Dockerfiles, images, networking, volumes, compose, and production hardening. Use for any deployable service. |
| `devops` | `github-actions` | Automate CI/CD with GitHub Actions: workflows, jobs, matrices, caching, artifacts, and reusable workflows. Use for build, test, and deploy pipelines. |
| `devops` | `gitlab-ci` | Configures GitLab CI/CD pipelines with stages, jobs, and GitLab Runner. Use for Git-native automation and deployment. |
| `devops` | `istio` | Operate a service mesh with Istio: sidecars, traffic routing, mTLS, observability, and resiliency. Use for Kubernetes service management. |
| `devops` | `jenkins` | Operate Jenkins CI/CD: pipelines as code, agents, shared libraries, credentials, and plugins. Use for build and release automation. |
| `devops` | `k8s-baremetal-multicluster` | Architects bare-metal and multi-cluster Kubernetes platforms using immutable Talos Linux, Cilium eBPF and BGP Control Plane, Rook-Ceph vs TopoLVM storage, Kubebuilder Go Operators, Backstage IDP, Cluster API, and vCluster. Use for platform engineering at scale. |
| `devops` | `kafka` | Design and operate Kafka event streaming: topics, producers, consumers, consumer groups, partitioning, and exactly-once. Use for event-driven systems. |
| `devops` | `kubernetes` | Deploy and operate applications on Kubernetes: workloads, services, config, scaling, and GitOps. Use for container orchestration at scale. |
| `devops` | `linux-ebpf-troubleshooting` | Diagnoses and resolves production Linux kernel, cgroups v2, network conntrack, deleted file descriptor leaks, and Kubernetes pod incidents using USE/RED methods, eBPF tools, and chaos drill labs. Use for 5-minute incident triage and root-cause isolation. |
| `devops` | `loki` | Operate log aggregation with Grafana Loki: agents, labels, queries (LogQL), retention, and dashboards. Use for log observability. |
| `devops` | `nginx` | Configure and operate Nginx: reverse proxy, load balancing, TLS, caching, and security headers. Use for web serving and proxying. |
| `devops` | `observability-llm` | LLM observability with Langfuse/LangSmith |
| `devops` | `observability-sre-highload` | Implements full-stack Observability (VictoriaMetrics, Loki, Vector, OpenTelemetry, Beyla eBPF, Pyroscope), SRE SLI/SLO/Error Budgets, and Highload Stateful clusters (CloudNativePG, Kafka KRaft Strimzi, ClickHouse Keeper). Use for resilient high-throughput production systems. |
| `devops` | `platform-engineering` | Platform engineering with Backstage/Port |
| `devops` | `prometheus-grafana` | Set up monitoring with Prometheus and Grafana: metrics, exporters, alerting rules, dashboards, and SLO tracking. Use for observability. |
| `devops` | `serverless-ai` | Serverless AI inference (Cloudflare Workers, Lambda) |
| `devops` | `sre-slos` | Define reliability with SRE practices: SLIs, SLOs, error budgets, and data-driven deploy decisions. Use for balancing features with reliability. |
| `devops` | `terraform` | Provision infrastructure as code with Terraform: resources, modules, state, workspaces, and remote backends. Use for cloud resource management. |
| `education` | `ai-coder-career-architect` | Accelerates AI-Native Developer, DevOps, and Platform Engineer careers with XYZ-formula resumes, production pet-project blueprints, Senior/Staff System Design (10k+ RPS, Multi-AZ), and technical interview prep. Use for portfolio packaging, resume rewriting, and interview readiness. |
| `education` | `explain-anything` | Deconstructs complex algorithms, distributed systems, research papers, and unfamiliar codebases using the Feynman method, progressive 3-layer depth, ASCII mental models, and runnable micro-examples. Use for technical teaching, onboarding, and deep comprehension. |
| `embedded` | `rust-embedded` | Write embedded firmware in Rust: ARM Cortex-M and RISC-V, no-std, HALs, and memory safety over C/C++. Use for IoT and safety-critical devices. |
| `engineering` | `ai-testing` | AI-powered test generation and validation |
| `engineering` | `claude-code-commands` | Use Claude Code effectively: slash commands, context management, hooks, MCP, permissions, and workflows. Use for agentic coding with Claude Code. |
| `engineering` | `clean-architecture` | Structure codebases with clean architecture: layers, dependency rule, use cases, ports and adapters. Use for maintainable large codebases. |
| `engineering` | `code-review` | Conduct effective code reviews: correctness, security, performance, style, and actionable feedback. Use for reviewing any pull request or diff. |
| `engineering` | `git-workflow` | Use Git effectively: branching, commits, rebase vs merge, history hygiene, conflict resolution, and collaboration workflows. Use for any git-based project. |
| `engineering` | `system-design` | Design scalable systems: requirements, architecture, data models, trade-offs, and scaling strategies. Use for architecture and interviews. |
| `engineering` | `test-driven-development` | Practice test-driven development: red-green-refactor, test design, refactoring safely, and coverage discipline. Use for reliable code evolution. |
| `finance` | `algorithmic-trading` | Build algorithmic trading systems: backtesting, strategy design, order execution, risk management, and market data pipelines. Use for quantitative finance. |
| `finance` | `risk-modeling` | Build financial risk models: VaR, CVaR, Monte Carlo simulation, stress testing, and portfolio risk decomposition. Use for quantitative risk management. |
| `frontend` | `angular` | Build Angular apps with components, signals, services, dependency injection, and testing. Use for structured frontends. |
| `frontend` | `astro` | Build content-focused websites with Astro: islands architecture, content collections, static generation, and integrations. Use for fast content sites. |
| `frontend` | `bun-runtime` | Run JavaScript/TypeScript with Bun: fast installs and builds, hot reload, built-in SQLite, fetch, and WebSocket. Use for all-in-one JS tooling. |
| `frontend` | `catalog-photo-mapper` | Audits, maps, and synchronizes e-commerce product catalog images across brands, series, and categories with zero cross-brand collisions, 1:1 studio aspect ratios, SQLite/CMS sync, and automated integrity tests. Use when fixing mismatched or broken product imagery. |
| `frontend` | `modern-css` | Use modern CSS: layout (grid/flex), custom properties, container queries, cascade layers, and responsive design. Use for maintainable styling. |
| `frontend` | `nextjs` | Build full-stack React applications with Next.js App Router, Server Components, API routes, middleware, and deployment. Use for production web apps. |
| `frontend` | `react-19` | Build modern user interfaces with React 19, including Server Components, Actions, hooks, and the new compiler. Use for any interactive UI work. |
| `frontend` | `svelte` | Build reactive UIs with Svelte 5: runes, stores, components, and transitions. Use for efficient interactive frontends. |
| `frontend` | `tailwind-v4` | Style with Tailwind CSS v4: smaller config, container queries, 3D transforms, and the v3 upgrade path. Use for utility-first responsive UIs. |
| `frontend` | `typescript` | Apply TypeScript for type-safe JavaScript: type design, generics, utility types, strict mode, and integration with modern tooling. Use for any JS codebase. |
| `frontend` | `vibe-seo-audit` | Audits and fixes SEO, SSR/prerendering, meta tags, Open Graph preview cards, sitemap.xml, robots.txt, PageSpeed/LCP performance, and curated GitHub/MCP/Cursor integrations for vibe-coded websites and SPAs. Use when fixing empty React/Vite root divs and search visibility. |
| `frontend` | `vibe-shop-normalizer` | Normalizes messy vibe-coded e-commerce HTML/CSS/JS storefronts into clean, light-themed, responsive Zero-CLS production sites with verified catalog imagery and passing DOM tests. Use when cleaning up multi-iteration storefront code and fixing layout shifts. |
| `frontend` | `vue` | Build reactive user interfaces with Vue 3: Composition API, reactivity, components, state, and tooling. Use for any Vue-based UI work. |
| `gamedev` | `game-physics` | Implement 2D/3D game physics: rigid bodies, collisions, constraints, raycasting, and performance optimization. Use for realistic game mechanics. |
| `gamedev` | `unity-ecs` | Build scalable Unity games with Entity Component System (ECS): systems, queries, jobs, burst compilation, and DOTS patterns. Use for high-performance Unity. |
| `healthcare` | `hipaa-compliance` | Implement HIPAA compliance in healthcare software: PHI protection, access controls, audit logging, encryption, and breach notification. Use for health IT security. |
| `healthcare` | `hl7-fhir` | Build healthcare integrations with HL7 FHIR: resources, operations, SMART on FHIR apps, and clinical data exchange. Use for health IT interoperability. |
| `media` | `frontend-slides-code` | Creates interactive, keyboard-navigable HTML/CSS/JS slide decks and technical presentations as code with zero external dependencies, live code blocks, SVG architecture diagrams, and PDF print export. Use for engineering talks, pitch decks, and interactive workshops. |
| `mobile` | `expo-rn` | Ship iOS and Android from one codebase with Expo: native features, OTA updates, EAS build, and no native tooling setup. Use for cross-platform MVPs. |
| `mobile` | `flutter` | Build cross-platform mobile apps with Flutter: widgets, state management, navigation, platform channels, and release builds. Use for iOS/Android/desktop. |
| `mobile` | `kotlin-android` | Build Android apps with Kotlin: Compose UI, coroutines, architecture components, and Gradle. Use for modern native Android development. |
| `mobile` | `swift-ios` | Build iOS apps with Swift and SwiftUI: views, state, navigation, concurrency, and Combine. Use for native Apple platforms. |
| `qa` | `browser-automation` | Automate browsers with Playwright: selectors, waits, assertions, screenshots, network interception, and CI. Use for E2E tests and scraping. |
| `qa` | `jest` | Write reliable JavaScript tests with Jest: unit tests, mocking, snapshots, coverage, and CI integration. Use for JS/TS testing. |
| `qa` | `pytest` | Test observable Python behavior with pytest: boundary cases, isolated fixtures, async results, and mocked dependencies. Start with examples that run without a service. |
| `security` | `api-security` | Secure web APIs: authentication, authorization, rate limiting, input validation, and abuse protection. Use for hardening any API. |
| `security` | `oauth2-jwt` | Implements OAuth 2.0 authentication and JWT-based authorization with refresh tokens. Use for secure API access. |
| `security` | `owasp-web-security` | Harden web applications against the OWASP Top 10: injection, XSS, auth flaws, CSRF, SSRF, and insecure dependencies. Use for any web app security review. |
| `security` | `secrets-management` | Manage secrets safely: vaults, rotation, environment variables, scanning, and least privilege. Use for protecting credentials and keys. |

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
- [Registry JSON](https://ssrjkk.github.io/agent-skills/skills_catalog.json)
- [Telegram Bot](https://t.me/ssrjkk_bot)
- [Architecture Guide](docs/ARCHITECTURE.md)
- [Release Notes](docs/RELEASE_NOTES_v4.0.md)
- [Roadmap](ROADMAP.md)
- [Issue Tracker](https://github.com/ssrjkk/agent-skills/issues)
- [IT Roadmaps](https://ssrjkk.github.io/agent-skills/roadmaps.html) (all 20 maps live — EN + RU)
- [Guides](https://ssrjkk.github.io/agent-skills/guides.html)

## Why this library

- **Curated, not generated** — hand-reviewed skills that pass a 5-dimension
  quality pipeline (completeness, depth, code quality, freshness, bilingual).
- **Agent Skills format** — the same `SKILL.md` convention native to
  Claude Code and supported by OpenCode, Cursor, Windsurf, and others. No
  lock-in: install once, use anywhere.
- **Bilingual (EN + RU)** — every skill ships a real Russian translation, not
  a machine one.
- **Works across every LLM/GLM ecosystem** — skills are written to work with
  Claude (Sonnet/Opus), OpenAI (GPT), Google (Gemini), and Zhipu GLM models.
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
