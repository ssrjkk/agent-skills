# In the Margins: local model pilot / Локальный пилот

**Measured, not a general benchmark.** On 2026-12-12 the three arms ran on an actual local Qwen3 model, not simulated model replies. All inputs were fictional telemetry. The only variable by treatment was prompt preparation: no tools, agent loop, paid API, warm-cache validation or Caveman proxy.

| Arm | Runs | Median input tokens | Median output tokens | Median wall time (ms) | Checks passed |
| --- | ---: | ---: | ---: | ---: | ---: |
| Baseline | 9 | 443 | 24 | 1821 | 21/36 |
| One concise instruction | 9 | 446 | 24 | 1787 | 21/36 |
| Margins explicit calibration | 9 | 120 | 30 | 994 | 24/36 |

Each arm uses 3 synthetic cases × 3 repeated trials. A run has 4 binary checks: exact JSON keys, matching case ID, matching failed test ID, and matching reason. Margins did not lose a check against its paired baseline on this fixture but passed only **24/36** overall, so **do not enable it based on this pilot**. The test deliberately repeats 40 caller-approved heartbeat lines; it is not representative of ordinary logs. Median paired time saved for Margins was about 824 ms, including about 0.10 ms median optimizer overhead. No real credentials or files are in the report.

[Raw per-run report](evidence/local-qwen3-0.6b-2026-12-12.json). Counts are returned by the local runtime; median output actually increases from 24 to 30 even as repeated inputs shrink. Costs and cached counts remain null. The server's cache was turned off by configuration and request; cache reuse was not separately audited. Do not compare these results with the four arms in the [provider protocol](../MARGINS-BENCHMARK.md) or present them as superiority.

## Reproduce

- [Qwen/Qwen3-0.6B-GGUF](https://huggingface.co/Qwen/Qwen3-0.6B-GGUF/tree/23749fefcc72300e3a2ad315e1317431b06b590a) Q8_0, revision `23749fefcc72300e3a2ad315e1317431b06b590a`; model SHA-256 `9465e63a22add5354d9bb4b99e90117043c7124007664907259bd16d043bb031`.
- [llama.cpp b13171](https://github.com/ggml-org/llama.cpp/releases/tag/b13171), revision `88405c1af`, Linux x86_64 CPU; Ubuntu x64 archive SHA-256 `9dfd06783e12d2d03db426fa77497f380acea847b8b3ce1c24b9d6b11b401e9b`.
- Install this project in a Python virtual environment. Download and verify the model and runner separately; the repository does not redistribute either.

```bash
llama-server -m Qwen3-0.6B-Q8_0.gguf --host 127.0.0.1 --port 8080 -c 4096 -np 1 -t 4 --cache-ram 0
# In a separate terminal:
python scripts/margins_local_pilot.py --endpoint http://127.0.0.1:8080 \
  --model 'Qwen/Qwen3-0.6B-GGUF@23749fefcc72300e3a2ad315e1317431b06b590a Q8_0' \
  --client 'llama.cpp b13171 88405c1af Linux x86_64 4 CPU threads' \
  --repeats 3 --seed 2026 --output pilot-new.json
```

The client permits only literal loopback, disables proxy discovery and follows no redirects. It accepts no external prompts, API credentials or user files. Timing will vary with load and hardware.

## По-русски

Это три сценария извлечения данных, а не проверка полноценного агента. На настоящей локальной Qwen3 медиана входа уменьшилась с **443 до 120 токенов**, но успешность составила только **24 из 36 проверок** у Margins против **21 из 36** у базового варианта. Вывод: свёртка повторов сработала на этом специально подобранном примере, включать оптимизацию по результату нельзя. Оригинальный Caveman, живые провайдеры, кеш и стоимость ещё не сопоставлены.
