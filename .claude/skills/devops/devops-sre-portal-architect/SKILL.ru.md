---
name: devops-sre-portal-architect
description: "Design an evidence-driven bilingual DevOps/SRE curriculum and validate stage IDs, prerequisite order and assessment requirements."
category: devops
tags: [devops, sre, platform-engineering, roadmaps, kubernetes, chaos-engineering, ai-infra]
models: [sonnet, opus, gpt-6, gemini-3, glm-5]
version: 1.0.0
created: 2026-10-28
updated: 2026-10-28
language: ru
original: devops-sre-portal-architect
author: ssrjkk
---
# DevOps & SRE Learning Portal

## Когда использовать

Проверяйте учебную программу при публикации перевода или изменении пререквизитов. Стабильные ID, явный порядок и проверяемый результат важнее числа этапов и обещаний трудоустройства.

## Быстрый старт

Сохраните код как `validate_track.py`. Создайте показанный учебный трек; достаточно Python 3.11+. Реальные лабораторные в портале должны выполняться во временной среде с явной инструкцией по очистке.

## Примеры

<!-- devops-contract-smoke -->
```python
import json
import sys
from pathlib import Path


def validate(data):
    errors = []
    baseline = None
    for locale in ("en", "ru"):
        seen = []
        stages = data.get(locale, [])
        for stage in stages:
            slug = stage["id"]
            if slug in seen:
                errors.append(f"{locale}: duplicate stage {slug}")
            for prerequisite in stage["requires"]:
                if prerequisite not in seen:
                    errors.append(f"{locale}: {slug} has unresolved prerequisite {prerequisite}")
            if not stage["proof"].strip():
                errors.append(f"{locale}: {slug} has no evidence requirement")
            seen.append(slug)
        if not seen:
            errors.append(f"{locale}: no stages")
        edges = [(stage["id"], tuple(sorted(stage["requires"]))) for stage in stages]
        if baseline is None:
            baseline = edges
        elif edges != baseline:
            errors.append("locale stage IDs or prerequisites differ")
    return errors


if __name__ == "__main__":
    track = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    problems = validate(track)
    print("\n".join(problems) if problems else "OK")
    raise SystemExit(bool(problems))
```

```bash
cat > track.json <<'JSON'
{
  "en": [
    {"id":"probes","requires":[],"proof":"Submit probe output"},
    {"id":"incident","requires":["probes"],"proof":"Submit a timeline and one corrective action"}
  ],
  "ru": [
    {"id":"probes","requires":[],"proof":"Сдайте вывод пробы"},
    {"id":"incident","requires":["probes"],"proof":"Сдайте хронологию и одно исправление"}
  ]
}
JSON
python validate_track.py track.json
```

## Пошаговая проверка

Задайте цель, пререквизит, ожидаемый артефакт, критерии, типичную проблему, очистку и официальный источник для каждого этапа. Отдельно проверяйте смысл перевода. Для инцидента оценивайте свидетельства и исправление, а не набор заученных команд.

## Валидация

Пример печатает `OK`. Переименуйте этап только в одном языке, перенесите пререквизит после зависимого этапа или уберите описание результата: ожидается код 1. Ревьюер также должен воспроизвести учебную работу по критериям.

## Ограничения

Проверяются порядок и метаданные, а не результаты обучения, доступность источников, полнота перевода и готовность к работе. Критерии, ссылки и прогоны лабораторных проверяйте отдельно. Не проводите учения на продакшене по умолчанию.

## Источники

- [Google SRE workbook: postmortems](https://sre.google/workbook/postmortem-culture/)
- [Kubernetes tasks](https://kubernetes.io/docs/tasks/)
