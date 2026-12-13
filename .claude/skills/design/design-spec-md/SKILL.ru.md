---
name: design-spec-md
description: "Составляйте проверяемые дизайн-спецификации в Markdown со сценариями, состояниями, токенами и критериями доступности."
category: design
tags: [design, engineering, russian]
models: [sonnet, opus]
version: 1.1
language: ru
original: design-spec-md
author: ssrjkk
---

# Design Spec in Markdown

> Одностраничный контракт: что пользователь видит, что делает и как проверить результат.

## Быстрый старт
Используйте отдельный каталог. Сохраните пример в `design-spec.md`, локальную проверку в `check_spec.py`.

## Когда использовать
- Передача в разработку форм, адаптивных блоков и изменений состояния интерфейса.
- Дизайн-ревью, когда результат нужно принимать по наблюдаемым признакам.

## Лучшие практики
- Отделяйте продуктовую цель от измерения. Для метрики укажите событие, числитель и знаменатель.
- Описывайте только реальные состояния, включая восстановление после ошибки. Ссылайтесь на семантические токены или задавайте значения для самостоятельного примера.
- WCAG 2.2 AA требует контраст 4.5:1 для обычного текста и 3:1 для крупного, с исключениями. Минимальный размер цели — 24 CSS px с исключениями; 44 CSS px ниже — требование дизайна, а не AA.

## Зависимости
Для Markdown ничего не нужно устанавливать. Необязательный скрипт использует Python 3.10+ и стандартную библиотеку.

## Примеры
У шаблона фиксированные английские заголовки; содержание можно писать на языке команды.

`design-spec.md`

```markdown
# Design spec: Notification preferences
## Goal
A signed-in reader can turn off weekly email without disabling security notices.
## Audience
Keyboard and mobile users; the account already has an email address.
## Tokens
- Surface #FFFFFF; text #17212B; action #174A80 with white text; focus #174A80 on white.
- 16px system text, 1.5 line height; spacing 8/16/24px; controls at least 44px high.
## States
- Ready: one labeled checkbox, one Save button, and text saying security notices stay on.
- Saving: keep selections and focus, show “Saving…” in the status region, suppress duplicate saves.
- Saved: announce “Preferences saved” without moving focus.
- Failure: keep choices, announce “Preferences not saved”, and allow retry.
## Responsive
- At 320 CSS px, stack controls, wrap labels and avoid page-level horizontal scrolling.
- At 720 CSS px and above, keep content under 44rem and preserve the same reading order.
## Accessibility
- Use native checkbox/button semantics. Clearly visible keyboard focus stays unobscured.
- Announce saves through role=status. For failed saves use a clear accessible error message.
- Test with keyboard, zoom and one supported screen reader; don't rely on color alone.
## Acceptance
- [ ] S1: Toggle Weekly email with Space, activate Save, hear success, reload and see it off.
- [ ] S2: Simulate a failed save, retain the selection, and retry without losing focus.
- [ ] S3: At 320 CSS px and 200% text zoom separately, no clipping or inaccessible controls.
## Out of scope
Changing the email address, unsubscribe links, and editing rules for security alerts.
```

`check_spec.py`

```python
import re
import sys
from pathlib import Path

required = {
    "Goal", "Audience", "Tokens", "States", "Responsive",
    "Accessibility", "Acceptance", "Out of scope",
}
text = Path(sys.argv[1]).read_text(encoding="utf-8")
headings = set(re.findall(r"^## ([^#\n]+)$", text, re.MULTILINE))
missing = required - headings
if missing:
    raise SystemExit("Missing headings: " + ", ".join(sorted(missing)))

acceptance = re.search(r"^## Acceptance\n(.*?)(?=^## |\Z)", text, re.MULTILINE | re.DOTALL)
items = re.findall(r"^- \[[ xX]\] (S\d+):\s+\S.*$", acceptance[1] if acceptance else "", re.MULTILINE)
if set(items) != {"S1", "S2", "S3"} or len(items) != 3:
    raise SystemExit("Expected exactly one checkbox each for S1, S2 and S3")
print("Structure OK")
```

## По шагам
1. Дайте каждому сценарию ID.
2. Согласуйте наблюдаемые критерии приёмки.
3. Проверьте структуру локально; затем отдельно прогоните сценарии на реальном интерфейсе.

```bash
python3 check_spec.py design-spec.md
```

## Проверка
Пример выводит `Structure OK`. Удалите раздел `States` или критерий приёмки: скрипт должен завершиться ненулевым кодом. Это не измерение удобства, не проверка ассистивных технологий и не подтверждение соответствия WCAG.

## Решение проблем
Если структура прошла, а интерфейс неверный, добавьте фиксированные данные или критерий с конкретным изменением на экране. Не добавляйте заголовки для формального прохождения проверки.

[WCAG 2.2](https://www.w3.org/TR/WCAG22/) · [CommonMark](https://spec.commonmark.org/)
