# Margins and Caveman: local warm/cold cache pilot

This experiment compares the unmodified client, one briefness instruction, the original pinned Caveman standalone proxy in compress mode, and Margins explicit calibration. All four arms send a single OpenAI-wire chat-completion request to the same local Qwen3 instance; only the Caveman arm routes that request through its proxy. Inputs are artificial logs, no executable tools or paid provider are involved. This is **not** the full provider or multi-turn agent benchmark.

## Result: 48 measured completions

Three synthetic cases, two trials, four arms, two cache states: six samples per cell. Results include failed checks. Available billing data: none. [Raw per-run results and proxy audit](evidence/local-qwen3-cache-2026-12-12.json).

| Arm | Cold input tokens | Warm cached / input | Output tokens | Cold ms | Warm ms | Checks per state |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Baseline | 442 | 441 / 442 | 24 | 2615 | 634 | 14/24 |
| Concise instruction | 446 | 445 / 446 | 24 | 2696 | 648 | 14/24 |
| Original Caveman proxy | 442 | 441 / 442 | 24 | 2700 | 654 | 14/24 |
| Margins explicit calibration | 120 | 119 / 120 | 30 | 1279 | 702 | 16/24 |

Token counts and times are medians. Caveman executed in compress/max mode; all 18 proxy requests (including priming) returned 200, all stored hashes were complete and equal before/after, and no request was marked eligible for compression. It is incorrect to infer that Caveman cannot compress other workloads. In this exact-repeat scenario all arms reused all but one input token when warm. Margins had a lower cold time, but its warm median was higher than baseline (and the median paired warm request was about 112 ms slower); warmup was excluded in both. No arm passed all checks. Do not use this result to turn optimization on automatically or claim superiority.

**По-русски:** реальная Qwen3, 48 измеренных ответов, четыре конфигурации. Caveman запустился, но ни один запрос не изменил. Margins сократил холодный вход с 442 до 120 токенов, однако при полном повторе кеш и так оставлял один новый токен, а медиана ответа выросла с 634 до 702 мс. Проверки не пройдены полностью. На провайдерах, многошаговых агентах и платном кеше выводы не проверены.

## Cache protocol

One slot, sequential requests. For each case/trial/arm/state, erase slot 0 with `POST /slots/0?action=erase`. Cold requires zero cached input. Warm first primes the exact same prompt with a one-token generation, then replays it; the measured request must report exactly the prompt length minus one cached tokens. This is a best-case exact replay. It does not show cross-turn preservation on evolving agent prompts, cache-write billing, or how Caveman's hosted service behaves.

Use server-reported `usage.prompt_tokens`, `usage.prompt_tokens_details.cached_tokens` and `usage.completion_tokens`. Do not treat the native `tokens_cached` slot field as the number reused. Measure response wall time including local proxy/client overhead on the treated arm. Warmup latency is reported separately and is not part of the warm request latency. Each response has four deterministic correctness checks and carries its own result; a failed test is not discarded.

Sources: [llama.cpp b13171 usage accounting](https://github.com/ggml-org/llama.cpp/blob/b13171/tools/server/server-task.cpp) · [Caveman v5.1.0 configuration](https://github.com/JuliusBrussee/caveman/blob/35c0b3066f039a5e49f07faec2585270da15e37f/docs/technical/configuration.md).

## Reproduce

1. Use the [same verified model and llama.cpp build](LOCAL-PILOT.md) as the first local pilot. Serve only on loopback. Create a temporary slot directory for the erase endpoint.
2. Build `./proxy/cmd/caveman-proxy` from Caveman `35c0b3066f039a5e49f07faec2585270da15e37f`, using Go 1.26.12; for a source archive without Git metadata pass `-buildvcs=false -mod=readonly`. The source archive SHA-256 used here was `aa8909aa7682d6bb6f334e3255f68b7aa35cd3269d9a4f12558011bacb8a845d`; no Caveman source or binary is redistributed by this project.
3. Point the proxy's documented `providers.openai.base_url` at the local llama.cpp instance. Use a dedicated temporary home and only the exact loopback host in the proxy's configured upstream allowlist. Run the proxy in `compress` mode on a second loopback port, with autonomous cache warming turned off. Do not provide any real credentials or configure a hosted fallback.

```bash
slot_dir=$(mktemp -d)
llama-server -m Qwen3-0.6B-Q8_0.gguf --host 127.0.0.1 --port 8080 \
  -c 4096 -np 1 -t 4 --slots --slot-save-path "$slot_dir/" --cache-ram 0 --cache-reuse 0
# After the proxy is running on a separate port:
python scripts/margins_cache_pilot.py --endpoint http://127.0.0.1:8080 \
  --caveman-endpoint http://127.0.0.1:8787 \
  --caveman-commit 35c0b3066f039a5e49f07faec2585270da15e37f \
  --model Qwen3-0.6B-Q8_0 --runtime 'llama.cpp b13171 x86_64, 4 CPU threads' \
  --repeats 2 --seed 2026 --output cache-new.json
```

For the optional read-only hash audit, add `--caveman-db PATH_TO_DEDICATED_CAVEMAN_DB` after pointing the proxy at an empty benchmark home. Do not use a real shared proxy store. The archived results were enriched with that same audit after both servers exited.

The benchmark client does not discover HTTP proxies or follow redirects. It sends only built-in fixtures to literal loopback. Model and proxy processes are separately configured by the operator. This experiment uses the standalone HTTP proxy; the official runtime's optional native hooks are not required and were not exercised.
