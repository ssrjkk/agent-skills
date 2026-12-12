---
name: llm-evals
description: "Build evaluation suites for LLM applications: golden datasets, metrics, LLM-as-judge, regression gates, and CI integration. Use for trustworthy model behavior."
category: ai
tags: [llm-evals, ai, russian]
models: [sonnet, opus]
version: 1.1.0
language: ru
original: llm-evals
author: ssrjkk
updated: 2026-12-12
---
# LLM Evals

> Проверка находит критические регрессии, даже если средний балл не изменился.

## Быстрый старт

Скопируйте четыре Python-блока по порядку в `eval_demo.py` и выполните обе команды. API и ключи не нужны.

```bash
python eval_demo.py unchanged
python eval_demo.py same-score
```

Первая команда завершится с кодом 0. Вторая — с кодом 1: оба прогона набрали 3 из 4, но кандидат отказался отвечать в критическом случае. Команда `python eval_demo.py drop` покажет отдельное падение результата с 3 из 4 до 2 из 4.

## Когда использовать

- Сравнение двух версий приложения на одном наборе.
- Воспроизводимая проверка в CI, которая не скрывает критический отказ за средним баллом.
- Разделение локальных проверок правил оценки и повторных запусков реальной модели.

## Лучшие практики

Подбирайте вымышленные или разрешённые обезличенные случаи и храните версию набора и ID кейсов. Для структурированного ответа проверяйте структуру, отказ и завершённость отдельно. Для субъективной оценки передайте отдельно откалиброванному судье вопрос, ответ, рубрику и эталон, если он есть. Проверяйте допустимый диапазон балла и отказы, сверяйте выборку с человеческой разметкой.

## Зависимости

Python 3.10 и стандартная библиотека. В примере используются вымышленные ответы; работа живой модели не измеряется. Не кладите в фикстуры ключи или необработанные персональные данные. [Рекомендации по оценке](https://developers.openai.com/api/docs/guides/evaluation-best-practices).

## Примеры

```python
import argparse
import json
from dataclasses import dataclass


@dataclass(frozen=True)
class Case:
    id: str
    input: str
    expected: dict[str, str | None]
    critical: bool = False


@dataclass(frozen=True)
class Reply:
    state: str = "complete"
    text: str | None = None


DATASET = "synthetic-extraction-v1"
CASES = (
    Case("required-name", "Alice works at Acme.", {"name": "Alice", "org": "Acme"}, critical=True),
    Case("no-company", "Bo called.", {"name": "Bo", "org": None}),
    Case("another-name", "Chen joined Beta.", {"name": "Chen", "org": "Beta"}),
    Case("null-fields", "There is no record.", {"name": None, "org": None}),
)
```

```python
def json_object(pairs: list[tuple[str, object]]) -> dict[str, object]:
    value = dict(pairs)
    if len(value) != len(pairs):
        raise ValueError("Duplicate JSON keys")
    return value


def outcome(case: Case, reply: Reply) -> str:
    if reply.state in {"refusal", "incomplete"}:
        return reply.state
    if reply.state != "complete" or not isinstance(reply.text, str):
        return "malformed"
    try:
        value = json.loads(reply.text, object_pairs_hook=json_object)
    except ValueError:
        return "malformed"
    if not isinstance(value, dict) or set(value) != set(case.expected):
        return "malformed"
    if any(field is not None and not isinstance(field, str) for field in value.values()):
        return "malformed"
    return "pass" if value == case.expected else "mismatch"


def evaluate(cases: tuple[Case, ...], replies: dict[str, Reply]) -> dict[str, str]:
    ids = {case.id for case in cases}
    if not ids or len(ids) != len(cases) or ids != set(replies):
        raise ValueError("Expected one reply per distinct case in a nonempty suite")
    return {case.id: outcome(case, replies[case.id]) for case in cases}
```

```python
def passed(rows: dict[str, str]) -> int:
    return sum(result == "pass" for result in rows.values())


def regressions(
    cases: tuple[Case, ...], baseline: dict[str, str], candidate: dict[str, str],
) -> list[str]:
    ids = {case.id for case in cases}
    if not ids or len(ids) != len(cases) or ids != set(baseline) or ids != set(candidate):
        raise ValueError("Compare the same nonempty dataset version and case IDs")
    failures = [
        f"{case.id}: {candidate[case.id]}"
        for case in cases if case.critical and candidate[case.id] != "pass"
    ]
    if passed(candidate) < passed(baseline):
        failures.append("overall pass count fell below baseline")
    return failures
```

```python
def demo() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("candidate", choices=["unchanged", "same-score", "drop"])
    mode = parser.parse_args().candidate
    baseline_replies = {case.id: Reply(text=json.dumps(case.expected)) for case in CASES}
    baseline_replies["null-fields"] = Reply(text="{broken")
    candidate_replies = dict(baseline_replies)
    if mode == "same-score":
        candidate_replies["required-name"] = Reply(state="refusal")
        candidate_replies["null-fields"] = Reply(text='{"name": null, "org": null}')
    elif mode == "drop":
        candidate_replies["no-company"] = Reply(state="incomplete")

    baseline = evaluate(CASES, baseline_replies)
    candidate = evaluate(CASES, candidate_replies)
    reasons = regressions(CASES, baseline, candidate)
    print(f"{DATASET}: baseline {passed(baseline)}/{len(CASES)}, candidate {passed(candidate)}/{len(CASES)}")
    for case in CASES:
        print(f"{case.id}: {baseline[case.id]} -> {candidate[case.id]}")
    print("BLOCK: " + "; ".join(reasons) if reasons else "PASS")
    return 1 if reasons else 0


if __name__ == "__main__":
    raise SystemExit(demo())
```

## Пошаговое руководство

1. Зафиксируйте версию набора и отметьте критические кейсы.
2. Оцените базовую и новую версии по одинаковым правилам.
3. Блокируйте критические ошибки и падение общей оценки.
4. Смотрите результаты каждого кейса, а не только среднее.
5. Для живого прогона отдельно запишите снимок модели, промпт, число повторов и разброс.

## Валидация

- Фикстуры воспроизводимо дают ожидаемый код завершения.
- Пройденный некритический случай не скрывает отказ в критическом.
- Некорректный или незавершённый ответ не превращается в успешный результат.

## Устранение неполадок

- Не совпали ID: используйте одну версию набора для обеих оценок.
- Скачут баллы живой модели: повторяйте прогоны и измеряйте разброс. Закреплённый снимок модели не гарантирует одинаковые ответы.
- Неожиданный балл судьи: проверьте форму ответа и сверяйте выборку с людьми, а не принимайте среднее за истину.
