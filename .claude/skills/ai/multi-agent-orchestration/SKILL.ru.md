---
name: multi-agent-orchestration
description: "Route independent tasks to bounded workers with typed handoffs and explicit partial failures."
category: ai
tags: [multi-agent-orchestration, ai, russian]
models: [sonnet, opus]
version: "1.0"
language: ru
original: multi-agent-orchestration
author: ssrjkk
---
# Multi-Agent Orchestration

## Когда использовать

Разделяйте работу между исполнителями, если у подзадач понятные входы и независимые результаты. Сначала сравните с одним процессом: вызовы моделей и общее состояние усложняют координацию. В примере две обычные функции считают слова и строки в синтетическом тексте.

## Быстрый старт

Демонстрация запускается без ключей и обращения к внешним сервисам.

```bash
python orchestration_demo.py
```

## Примеры

<!-- bounded-ai-smoke -->
```python
from collections.abc import Callable
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass


@dataclass(frozen=True)
class Job:
    id: str
    kind: str
    text: str


@dataclass(frozen=True)
class Result:
    status: str
    value: int | None = None


def word_count(text: str) -> int:
    return len(text.split())


def line_count(text: str) -> int:
    if not text.strip():
        raise ValueError("cannot count a blank document")
    return len(text.splitlines())


WORKERS: dict[str, Callable[[str], int]] = {
    "words": word_count,
    "lines": line_count,
}


def orchestrate(jobs: list[Job]) -> dict[str, Result]:
    if len(jobs) > 6 or len({job.id for job in jobs}) != len(jobs):
        raise ValueError("batch too large or duplicate job ID")
    if any(len(job.text) > 2000 for job in jobs):
        raise ValueError("job text too long")
    with ThreadPoolExecutor(max_workers=2) as pool:
        pending = {
            job.id: pool.submit(WORKERS[job.kind], job.text)
            for job in jobs
            if job.kind in WORKERS
        }
        final: dict[str, Result] = {}
        for job in jobs:
            future = pending.get(job.id)
            if future is None:
                final[job.id] = Result("unsupported-kind")
                continue
            try:
                final[job.id] = Result("ok", future.result())
            except ValueError:
                final[job.id] = Result("invalid-input")
    return final


if __name__ == "__main__":
    jobs = [
        Job("one", "words", "red blue"),
        Job("two", "lines", "a\nb"),
        Job("bad", "lines", " "),
        Job("other", "unknown", "text"),
    ]
    for job_id, result in orchestrate(jobs).items():
        print(job_id, result.status, result.value)
```

## Пошаговая настройка

1. Определите типизированные ID, виды работ и статусы результата. Заранее назначьте владельца каждого изменяемого ресурса.
2. Направляйте задания только зарегистрированным исполнителям, валидируйте передачу и ограничивайте объём пакета. Возвращайте результаты в предсказуемом порядке: по ID или входному порядку.
3. Для удалённого исполнителя задайте дедлайн транспорта и определите отмену. Повторяйте только временные сбои, ограничивая число попыток; повторяемые операции с эффектами должны быть идемпотентны.

## Валидация

Сохраните код как `orchestration_demo.py` и запустите на Python 3.11+. Два корректных задания вернут `ok 2`, пустой документ — `invalid-input`, неизвестный тип — `unsupported-kind`. При дублирующихся ID и слишком большом пакете обработка не начнётся.

## Ограничения

Проверяются порядок, маршрутизация, границы и частичные сбои, а не ускорение, удалённая координация, совместная работа моделей, гарантированная доставка или жёсткая отмена. Тайм-аут ожидания future не останавливает исполняющийся поток, а выход из executor ожидает работу. Здесь функции ограничены; для удалённых задач используйте инфраструктуру с дедлайнами. Записывайте в журнал ID и статус, не весь вход.

## Источники

- [Python executors and futures](https://docs.python.org/3/library/concurrent.futures.html)
- [Anthropic: parallelization and orchestrator-workers](https://www.anthropic.com/research/building-effective-agents)
