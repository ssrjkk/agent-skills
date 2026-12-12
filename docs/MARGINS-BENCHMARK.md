# In the Margins benchmark / Бенчмарк In the Margins

## Quick start / Быстрый запуск

Use a fresh JSON output filename. This example checks the harness only; its numbers are synthetic, not measurements or savings claims.

Используйте новое имя выходного JSON. Пример проверяет только работу стенда: числа искусственные, выводы об экономии из них делать нельзя.

```bash
cat > lean-cases.json <<'JSON'
[
  {
    "id": "normalize-tags",
    "prompt": "Normalize tag names while preserving case-sensitive IDs.",
    "rubric": "Award equal points for correctness, completeness, and clear caveats.",
    "test_suite": "fixture:v1"
  }
]
JSON
python scripts/margins_benchmark.py --cases lean-cases.json --output fixture-report.json \
  --model fixture --client fixture --repeats 3 --seed 2026 \
  --caveman-commit 35c0b3066f039a5e49f07faec2585270da15e37f --fixture
```

## Local model pilot / Локальная модель

A [three-arm local Qwen3 pilot](margins/LOCAL-PILOT.md) is available with a raw report and reproduction command. It measures real local inference, not the original Caveman proxy, warm caching, a complete agent loop or provider billing. It does not close the four-arm comparison below. A second [local four-arm cache pilot](margins/CACHE-PILOT.md) includes the actual pinned Caveman proxy, which forwarded the fixture unchanged; it still does not represent a provider or multi-turn benchmark.

[Локальный пилот на Qwen3](margins/LOCAL-PILOT.md) содержит реальные замеры и команду воспроизведения. Он не заменяет сравнение четырёх полных конфигураций.

## Provider measurements

Replace `--fixture` with the last argument group `--runner python /absolute/path/to/adapter.py`, and use exact model and client versions. This CLI never calls providers directly. Only execute your own reviewed adapter and choose a provider budget before launching. Stdin is one JSON object. Each invocation starts in a fresh temporary work directory; that is isolation of working files, **not** an OS or credential sandbox. The runner can access the host/network, so run it in your own restricted test environment for agent work. Never put credentials in the manifest or argv.

Request fields: `schema` (1), `arm`, `model`, `client`, `case_id`, `prompt`, `rubric`, `test_suite`, `trial`, `seed`, `cache_state`, `caveman_repository`, `caveman_commit`, and optional-in-effect `concise_instruction` (null other than concise). Reply with one JSON object on stdout. Echo `arm`, `model`, `client`, `case_id`, `trial`, `seed`, `cache_state`, and the exact `caveman_commit` in that arm, plus `usage_source: "provider"`, `cache_state_verified: true`, `elapsed_ms`, and the following `metrics`:

| Metric | Definition |
| --- | --- |
| `input_tokens` | Provider-reported total input, including cache reads/writes and all optimizer requests. |
| `output_tokens` | Provider-reported output, normalized to include billed reasoning if disjoint. Do not double count. |
| `cached_input_tokens` / `cache_write_input_tokens` | Disjoint read/write input subsets; normalize provider schemas before comparison. |
| `cost_usd` | Actual attributable service cost or precisely reconstructible billing using dated rates, including cache writes if charged; record the billing method with the experiment. |
| `elapsed_ms` | Top-level timed run from initial request through final response, including optimization and tool work, excluding instructions-independent environment setup/cache priming. The harness also separately records subprocess time including setup. |
| `tool_calls` | Attempted external tool calls across all steps, including retries. |
| `tests_passed`, `tests_total` | Held-out deterministic suite; run the same pinned test suite regardless of condition. Failed runs must not disappear. |
| `quality` | Blind, fixed rubric score in [0,1], independent of token count and style. |
| `optimizer_ms`, `optimizer_tokens` | Net overhead included in elapsed/usage totals, separately attributed for diagnosis; use zero only when verified zero. |

Unknown token, cache, cost and optimizer token counts are `null`, not zero. Adapter must report failed tasks as failed tests or lower quality, not omit outcomes. Transport/protocol failures abort without a report, so retain them in the experiment log and rerun the full matched batch only after addressing the issue.

Run four separate configurations with identical model, client, timeout, tools, repository snapshot and grader: standard client/native caching, standard client + single concise instruction, original upstream Caveman using a documented pinned commit/version and documented level/native proxy configuration, and In the Margins on the same client. Do not disable existing native optimization in the first two arms. Keep each sample independent; isolate cold prefixes across arms and warm only the matching stable prefix within each arm; attest that setup in the adapter and retain provider usage separately from the reported cache state. The harness shuffles arm order within each case/trial/cache block and scores each state independently. Archive runner code and revision, harness revision, task and test hashes, exact Caveman mode and commit, provider/runtime settings, pricing date, and the rubric prior to publication. External scorer calls must be scored/costed separately or done blind offline, consistently across all arms.

Medians and paired deltas report their own sample counts. Positive baseline-minus-arm deltas mean less in that metric, not necessarily better quality. The optional observational benefit flag needs no detected paired quality/test regression, all tests passing, and positive full-coverage cost or latency delta. It is not a significance test or a claim of model superiority. Report multiple trials across workloads and models with dispersion and failures, including repeats with no measurable benefit.

## Измерения на моделях

Вместо `--fixture` укажите последним аргументом `--runner python /абсолютный/путь/к/adapter.py` и точные версии модели и клиента. Стенд не обращается к провайдерам самостоятельно. Запускайте только доверенный адаптер с ограниченным бюджетом и в изолированном окружении: отдельная временная папка не ограничивает доступ процесса к системе, секретам или сети. Манифест и аргументы не должны содержать ключи.

Адаптер читает один JSON из stdin и возвращает один JSON в stdout по схеме выше. Сравниваются четыре режима одинакового агента: штатный, одна инструкция отвечать кратко, оригинальный Caveman на указанном коммите и In the Margins. Версии модели, инструменты, лимиты, снимок кода и независимые тесты одинаковы; штатное кеширование не отключается. Для холодного и тёплого кеша используются раздельные прогоны; прогрев фиксируется отдельно. Для Caveman сохраняйте точную конфигурацию и уровень. Не убирайте неуспешные результаты из итогов.

Адаптер измеряет полное время задачи вместе с накладными расходами оптимизатора, входные и выходные токены, чтение и запись кеша, цену при наличии, вызовы инструментов, тесты и слепую оценку качества по заранее заданной рубрике. Неизвестные значения передаются как `null`, не как ноль. В отчёте есть медианы и парные разницы с контрольной группой. Флаг наблюдаемой пользы требует прохождения тестов, отсутствия ухудшения качества и улучшения полной выборки по времени или стоимости. Это не статистическое подтверждение превосходства.
