# Wave one: remaining bilingual skills

13 December 2026 UTC. Both language editions were revised and checked. The
results below cover the listed fixtures; they are not a hosted integration,
production benchmark, or security certification.

| Skill | Reproduced scope |
| --- | --- |
| [agent-development](../../.claude/skills/ai/agent-development/SKILL.md) | A bounded local read-only dispatcher tests valid calls, invalid inputs, repeated calls and exhausted budgets; no model called. |
| [multi-agent-orchestration](../../.claude/skills/ai/multi-agent-orchestration/SKILL.md) | Local jobs verify ordered partial results after a failure, reject duplicate and oversized inputs before dispatch. No model cooperation or deadline guarantee. |
| [mcp-servers](../../.claude/skills/ai/mcp-servers/SKILL.md) | MCP Python SDK client and server exercised over real local stdio: initialization, tool invocation, schema rejection and resource reads. No hosted HTTP or identity. |
| [llm-finetuning](../../.claude/skills/ai/llm-finetuning/SKILL.md) | Executed data split and formatter on synthetic cases; TRL wiring checked syntactically only. No training, GPU or model quality measurement. |
| [mlops](../../.claude/skills/ai/mlops/SKILL.md) | MLflow registry backed by temporary SQLite: promote and restore an alias without deleting the candidate. No remote tracking or deployment tested. |
| [margins](../../.claude/skills/ai/margins/SKILL.md) | Executed SDK calibration and bounded read examples with synthetic input. No provider cache-hit rates or savings demonstrated. |
| [llm-guardrails](../../.claude/skills/ai/llm-guardrails/SKILL.md) | Normal synthetic read-only validation fixture checks expected input handling and tool scope. Not an injection-resistance or privacy benchmark. |
| [claude-code-commands](../../.claude/skills/engineering/claude-code-commands/SKILL.md) | Official CLI 2.1.346 installed and queried for help and version; instruction format checked. No credentials, model invocation, hooks or MCP. |
| [code-review](../../.claude/skills/engineering/code-review/SKILL.md) | Local report regression distinguishes a legitimate zero from missing data before and after a fix. No security exploitation or live repository changes. |
| [explain-anything](../../.claude/skills/education/explain-anything/SKILL.md) | Bilingual binary search examples match the reference on 1,764 deterministic inputs. Instructional outcomes for real learners were not measured. |
| [ai-coder-career-architect](../../.claude/skills/education/ai-coder-career-architect/SKILL.md) | Validates synthetic evidence and recomputes median and percentage from trace data. No hiring or automated screening outcomes claimed. |
| [api-security](../../.claude/skills/security/api-security/SKILL.md) | Offline policy tests allowed reads, missing records and known roles on toy data. No production HTTP or security certification. |
| [oauth2-jwt](../../.claude/skills/security/oauth2-jwt/SKILL.md) | PyJWT locally validates ordinary signed synthetic claims using a generated key. No live token exchange, SSO or provider integration. |
| [owasp-web-security](../../.claude/skills/security/owasp-web-security/SKILL.md) | SQLite verifies prepared query bindings for both locales and an empty result on normal data. Not an ASVS assessment. |
| [secrets-management](../../.claude/skills/security/secrets-management/SKILL.md) | Checks present, missing and blank local configuration without logging a secret value. No real secret backend or rotation tested. |
| [clickhouse](../../.claude/skills/database/clickhouse/SKILL.md) | Real chDB MergeTree query asserts count 2, sum 5 and a primary-key plan. No distributed topology or throughput claim. |
| [mysql](../../.claude/skills/database/mysql/SKILL.md) | Real MySQL Community 8.4.13 executed the fixture, returns ordered (2,700), (1,250) after rollback and chooses the expected composite index. No production benchmark. |
| [postgresql](../../.claude/skills/database/postgresql/SKILL.md) | PostgreSQL 17.5 through PGlite confirms rollback of the temp relation, CHECK rejection and two actual EXPLAIN rows. No network, replication or failover. |
| [prisma-orm](../../.claude/skills/database/prisma-orm/SKILL.md) | Prisma 7.10.1/SQLite migrated, generated and typechecked the client; two nested write/revert runs preserved invariants and migration status. |
| [vector-databases](../../.claude/skills/database/vector-databases/SKILL.md) | Qdrant exact local retrieval and pgvector 0.8.1 on PGlite both found the expected IDs with matching scores. No distributed ANN benchmarks. |

## Native checks still pending

- **MongoDB**: baseline client logic reproduced with PyMongo 4.20.3 and
  mongomock 4.3.0 only. The signed official MongoDB 8.0.40 server aborts
  before it can listen: the runner does not expose CPU topology sysfs needed
  by tcmalloc. Do not infer real query or replica-set behavior from the mock.
- **Elasticsearch**: the bilingual HTTPS client contract is covered by two
  local TLS fixtures. Official Elasticsearch 9.6.0 fails before it can
  listen because this runner lacks `/proc/self/coredump_filter`. A native
  opt-in test checks certificate, required authentication, role and exact
  queries against an already running dedicated loopback server; it has not
  been counted as a native pass.

DB companion exercises now use a strict explicit asset manifest. The
publisher resolves supported relative links to the GitHub source; wheel,
sdist, npm and portable exports include the declared files, not temporary
databases, generated code or unrelated files. Changing a recorded companion
file invalidates the corresponding review.

The replay entry points are `tests/test_bounded_ai_skill_examples.py`,
`tests/test_ai_workflows_skill_examples.py`,
`tests/test_wave1_engineering_education_skill_examples.py`,
`tests/test_defensive_security_skill_examples.py`,
`tests/test_database_skill_wave_one.py`, and
`tests/test_spark_search_skill_examples.py`. The DB source directories
document commands for the separate native engines. No external model or
production endpoints were queried.
