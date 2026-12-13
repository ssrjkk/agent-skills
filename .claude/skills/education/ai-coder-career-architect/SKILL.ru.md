---
name: ai-coder-career-architect
description: "Соберите инженерное портфолио и резюме с доказательствами; потренируйте обсуждение компромиссов без выдуманных достижений."
category: education
tags: [career, resume, interview-prep, system-design, portfolio, education, devops]
models: [sonnet, opus, gpt-6, gemini-3, glm-5]
version: 1.1
created: 2026-10-28
updated: 2026-12-13
language: ru
original: ai-coder-career-architect
author: ssrjkk
---

# AI Coder Career Architect

> Покажите, что изменили, как это проверили и чего пока не знаете.

## Быстрый старт
Выберите одну роль, один проект и самое сильное подтверждение, которым можно поделиться. Опишите действие → результат → доказательство.

## Когда использовать
- Когда улучшаете портфолио или заменяете общие обязанности конкретными результатами.
- Когда готовитесь обосновать архитектурные решения, метрики и компромиссы на интервью.

## Лучшие практики
- Укажите исходное состояние, условия выборки, источник и свой вклад. Не выдумывайте метрики: если достоверных чисел нет, используйте проверяемый качественный результат.
- Небольшое воспроизводимое демо лучше списка технологий. Dockerfile и зелёный CI не доказывают готовность к production.
- Определите SLO, профиль нагрузки и условия отказа до выбора хранилища и резервирования. RTO — время восстановления, RPO — допустимое окно потери данных; не заявляйте их без прогона восстановления.

## Зависимости
Python 3.10+ и стандартная библиотека. CSV вымышленный; расчёт показывает проверяемую арифметику, а не подтверждает чей-либо опыт.

## Примеры
Сохраните оба файла. По реальному контролируемому измерению можно было бы написать: «Сократил медиану локальной сборки с 12,0 с до 9,0 с на пяти сопоставимых запусках, переиспользовав выходы предыдущей сборки». Не указывайте механизм, если не проверяли, что результат получен именно так.

`timings.csv`

```csv
baseline_s,comparison_s
10,8
11,8
12,9
13,10
14,10
```

`summarize.py`

```python
import csv
import math
from pathlib import Path
from statistics import median

with Path("timings.csv").open(encoding="utf-8", newline="") as file:
    rows = list(csv.DictReader(file))
if len(rows) < 5:
    raise SystemExit("At least five comparable runs are required for this fixture")
baseline = [float(row["baseline_s"]) for row in rows]
comparison = [float(row["comparison_s"]) for row in rows]
if any(not math.isfinite(sample) or sample <= 0 for sample in baseline + comparison):
    raise SystemExit("Timings must be finite and positive")

before, after = median(baseline), median(comparison)
reduction = (before - after) / before * 100
print(f"n/group={len(rows)}; {before:.1f} s -> {after:.1f} s; reduction={reduction:.1f}%")
```

## По шагам
1. Зафиксируйте стенд и условия сравнимых запусков, сохраните замеры.
2. Пересчитайте утверждение, сохранив ограничения и отметки о вымышленных данных.
3. Для интервью выберите требования, оцените узкое место, обсудите альтернативы и план проверки восстановления.

```bash
python3 summarize.py
```

## Проверка
Вымышленный пример: по пять запусков, медианы 12,0 и 9,0 с, относительное сокращение 25,0%. Для настоящего портфолио приложите данные или воспроизводимый лог. Не обещайте оценку ATS и не выводите SLO из локальных замеров.

## Решение проблем
Если нельзя воспроизвести метрику или объяснить ваш личный вклад, сузьте утверждение. Не публикуйте рабочие логи, данные клиентов и внутренние URL.

[Yale accomplishment statements](https://ocs.yale.edu/resources/writing-impactful-resume-bullets/) · [Python median](https://docs.python.org/3/library/statistics.html#statistics.median) · [NIST contingency planning](https://csrc.nist.gov/pubs/sp/800/34/r1/upd1/final)
