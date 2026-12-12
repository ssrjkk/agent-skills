# In the Margins: adaptive optimization for agent hosts

[Русский](README.ru.md) · [Library skill](../../.claude/skills/ai/margins/SKILL.md)

In the Margins is an MIT-licensed, standard-library SDK inside Agent Skills. The existing CLI uses Click. It produces a plan, not an autonomous agent: it does not proxy requests, run tools, change credentials, send data, or accept instructions from logs. The host must apply the plan at its request boundary.

## Modes and integration

| Mode | Production policy |
| --- | --- |
| Adaptive | Fold attested logs only after a measured benefit; suggest concise wording under context pressure or on simple tasks. |
| Eco | Same measurements gate; recommend low depth for simple work and concise natural language. |
| Balanced | Same gate; only fold attested logs, no style instruction; medium recommendation unless the task is critical. |
| Deep | No folding or style instruction; recommend high depth. |
| Audit | No folding or style instruction; recommend high depth, preserve evidence and report gate sample count. |
| Off | Return the original blocks, with no recommendations or state reads in the CLI. |

1. Preserve exact host system instructions, ordered tools/schemas and pinned/cached message prefix. Give In the Margins only typed blocks plus the length of that prefix. Replace only the returned changed suffix blocks; leave the underlying provider request intact.
2. Mark a log as foldable only when you control its schema and know the exit code was zero. Allowlist exact boilerplate lines. Only consecutive identical runs are folded, and only when the byte count drops. Keep `plan.originals` outside model context, and give the authorized host access to originals by block index. Never fold code, errors, test evidence or arbitrary third-party logs.
3. Keep native compaction and native reasoning as the defaults. Reasoning recommendations are conceptual. Map an override only when the host explicitly attests the exact model/client supports the level and that changing effort does not change the cache boundary. The SDK also requires separate measured benefit for the exact baseline → target effort, plus an explicit current level. Missing evidence leaves the recommendation advisory. No provider parameters are sent by the SDK. Put any style hint in a host-approved dynamic slot outside the reusable prefix; do not append it if its placement would invalidate that prefix.
4. Supply actual context accounting and a caller-approved checkpoint. With insufficient context, `advise_context` recommends native compaction when available, or review of a complete checkpoint for a **new** session; no history is automatically deleted. `load_skills` selects bounded local allowlisted skills, not scripts or network downloads. Review as data and validate the actual provider token budget before inclusion.
5. Reuse a result only if the tool is explicitly read-only/cacheable and the scope, identity/permissions, workspace/data revision and arguments still match. Use `ToolHistory` per host session; it advises replanning for repeated failures and confirmation for an already completed single-shot action. It neither authorizes nor executes tools. Avoid adding speculative calls solely for measurements.

```bash
pip install -e .
agent-skills margins plan request.json
agent-skills margins plan request.json --state .private/margins
agent-skills margins record .private/margins measured-pair.json
agent-skills margins stats .private/margins SCOPE_FROM_PLAN
agent-skills margins checkpoint .private/margins SESSION --write checkpoint.json
```

Minimal `request.json`:

```json
{
  "capabilities": {"model": "your-pinned-model", "client": "your-client-version"},
  "blocks": [{"text": "Existing stable instruction"}, {"text": "Task"}],
  "pinned_prefix": 1,
  "workload": "maintenance",
  "mode": "adaptive"
}
```

The SDK exports `plan`, `scope_key`, `advise_context`, `ToolHistory`, `load_skills` and `LocalState` from `claude_skills.margins`. Checkpoint JSON fields: `goal`, `decisions`, `next_steps`, `references`; save only reviewed, non-secret material. The local directory is opt-in and must be private to the operator; storage is not encrypted. The CLI output includes originals and should not be copied into external logging or model context. There is no built-in telemetry.

A measured pair uses `scope`, `baseline` and `optimized`. Each measurement has `input_tokens` (including cached), `output_tokens`, `cached_tokens`, `elapsed_ms`, `tool_calls`, `passed`, `quality` (0–1), and optional `cost` (same currency for both arms). Use comparable end-to-end runs; include all overhead, recovery and retries. At least three matching pairs are required; the last eight are evaluated. Any failed optimized test, lower quality or fewer cache-hit tokens disables automatic optimization. The gate also requires at least 5% less measured cost (or uncached-input-plus-output tokens if all costs are unavailable) and no more than 5% additional latency. These are conservative operational thresholds, not statistical significance. Unknown costs stay unknown. Calibrate explicitly in a test harness; do not force calibration on normal traffic.

Record effort trials separately with `scope_key(caps, workload, mode, allowlist, effort_transition=("medium", "low"))`.
Measure them with the same prompt, tools, cache conditions and base optimization on both sides. Then pass
`current_effort="medium", allow_auto_effort=True` to the SDK planner. Existing base-policy observations
remain valid for log folding; they cannot authorize a reasoning change. The CLI continues to report recommendations only.

## Caveman research and evaluation

[Benchmark runner and protocol](../MARGINS-BENCHMARK.md).

Reference is the signed [Caveman v5.1.0 release](https://github.com/JuliusBrussee/caveman/releases/tag/v5.1.0), commit `35c0b3066f039a5e49f07faec2585270da15e37f`. Repository main inspected at `c5fea1e0b4f1a619f1c92f0ca5faa78d746bff97`; benchmark arms should use the signed release so the baseline is stable. Caveman combines an optional terse style skill with a local Go proxy, deterministic transforms and a trim-2 selector; it can cache stable prefixes and recover original outputs. The proxy is valuable when host changes are impractical, but adds another request path, a local retention surface and recovery calls. Incorrectly targeted transforms can cost more.

[Caveman's license matrix](https://github.com/JuliusBrussee/caveman/blob/v5.1.0/LICENSING.md): the current repo is Apache-2.0, historical MIT/BSL releases keep their own terms and notices, and the hosted service is separate. In the Margins uses original code, no Caveman code, prompt, weights or licensed content embedded. Read upstream terms before distributing an upstream runtime with a benchmark runner.

Upstream's [Sonnet trim-2 study](https://github.com/JuliusBrussee/caveman/blob/v5.1.0/benchmarks/trim2-bench/results/claude-REPORT.md) reports 32/32 successful tasks in both arms with 16.3% fewer input tokens and 42.9% lower modeled cost in its setup. Output tokens grew, three recovery calls were made, and a full-file review control cost more. The benchmark is one model, one run per task, and not a comparison against this In the Margins implementation.

Keep provider-native cache and reasoning behavior fixed: [OpenAI prompt caching](https://developers.openai.com/api/docs/guides/prompt-caching), [Claude adaptive thinking](https://platform.claude.com/docs/en/build-with-claude/adaptive-thinking), [Gemini caching](https://ai.google.dev/gemini-api/docs/caching). The SDK does not assume equal token pricing or that moving text always improves cache hits.

Compare unmodified, concise-only, real pinned Caveman, and In the Margins using the same tasks, independent test suite, quality rubric, model snapshot, client, tool policy, execution limits and cold/warm cache strata. Balance order, run repeated trials, use fresh workspaces and isolated cache scopes where supported, record overhead in end-to-end results, and blind human review to the arm. No live provider comparison or superiority claim is bundled. Offline tests verify contracts and benchmark plumbing only.
