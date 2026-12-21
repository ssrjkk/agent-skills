---
name: plain-language
description: "Редактируйте инструкции и тексты продукта на понятном языке с детерминированным линтером длины предложений, пассивного залога, номинализаций, размытых слов и двусмысленных требований."
category: communications
tags: [plain-language, writing, editing, communications, style, linter, technical-writing]
models: [sonnet, opus, gpt-6, gemini-3, glm-5]
version: 1.0.0
created: 2026-12-21
updated: 2026-12-21
language: ru
original: plain-language
author: ssrjkk
---

# Понятный язык

> Если предложение пришлось перечитать, читателя подвёл автор, а не читатель.

## Быстрый старт
1. Сохраните текст как `before.txt` и запустите линтер из раздела «Примеры»; исправляйте по одному правилу, начиная с верха файла.
2. Делите длинные предложения, называйте действующее лицо в пассивных конструкциях, превращайте номинализации обратно в глаголы, а размытые слова заменяйте точным выбором.
3. Повторяйте, пока линтер не напечатает `Plain language OK`, затем прочитайте результат вслух и верните любой факт, потерянный при правке.

## Когда использовать
- Когда редактируете инструкции, release notes, микрокопирайтинг интерфейса, онбординг, тексты ошибок или шаблоны поддержки, по которым люди действуют в спешке.
- Когда в документации завелись длинные предложения, пассив и слова вроде «appropriate» или «as needed», скрывающие решение.
- Когда текст пойдёт в перевод: короткие контролируемые предложения снижают стоимость и неоднозначность для переводчиков и локализаторов.
- Для правки тона и голоса используйте `communications/humanize-copy-pro`; для переписывания RFC и release notes с опорой на факты — `communications/no-slop-writing`.

## Лучшие практики
- **Одна мысль на предложение.** Инструкции: не больше 20 слов. Описания: не больше 25. Делите по «and», «which» или «because», а не накапливайте запятые.
- **Называйте действующее лицо и используйте активный залог.** «The editor deletes drafts after 30 days», а не «Drafts are deleted after 30 days». Пассив допустим, только когда деятель действительно неизвестен или неважен; вывод линтера — повод проверить, а не приговор.
- **Глаголы вместо номинализаций.** «Decide», «export», «install» вместо «make a decision», «perform an export», «carry out an installation».
- **Одно слово для одной вещи.** Выберите «select» или «choose» и держите его на весь текст; определите термин продукта один раз и повторяйте его точно.
- **Точность вместо вежливой размытости.** Заменяйте «appropriate», «relevant», «various», «properly», «as needed», «etc.» конкретным вариантом, лимитом или списком.
- **Говорите, какое это требование.** «Must» для обязательного, «can» для возможности, повелительное наклонение для шага («Press Save.»). Избегайте «should»: читатель не понимает, обязателен ли шаг.
- **Структурируйте инструкции.** Сначала цель, предпосылки до первого шага, нумерованный список с одним действием на пункт, предупреждения — перед действием, которое они защищают.
- **Сохраняйте факты, термины и предупреждения о безопасности.** Упрощение никогда не означает выбросить лимит, единицу измерения, предупреждение или юридически обязательную фразу; держите числа, единицы и даты в одном формате.
- **Прочитайте результат вслух.** Линтер ловит шаблоны, а не смысл: убедитесь, что отредактированный текст говорит то же самое и что новый читатель может его выполнить.

## Зависимости
Для линтера нужен Python 3.10+ и никаких пакетов. Другие инструменты не требуются.

## Примеры

Первый черновик с типичными проблемами (`before.txt`):

```text
# Delete a workspace

A workspace can be deleted by an administrator after all projects in it are archived, and the action cannot be undone.

Before you start, make a selection of the workspace and perform an export of its projects, because the data should be kept until the deletion is complete.

Choose the appropriate option in the dialog and repeat the process for the various archived projects as needed.

Select Delete, confirm the workspace name, and wait for the confirmation email.
```

Линтер: код выхода 1 перечисляет каждую находку с номером предложения и правилом; на чистом тексте печатает `Plain language OK`.

```python
from pathlib import Path
import re
import sys

MAX_WORDS = 25
WORD = re.compile(r"[A-Za-z0-9][A-Za-z0-9'’-]*")
PASSIVE = re.compile(
    r"\b(?:is|are|was|were|be|been|being)\s+(?:\w+ed|written|shown|done|made|given|taken|sent|kept|set|put|held|run|built|found|known|read)\b",
    re.I,
)
NOMINAL = re.compile(
    r"\b(?:make|makes|made|making|perform|performs|performed|provide|provides|provided|carry out|carries out|conduct|conducts|give|gives|take|takes)"
    r"\s+(?:a|an|the)\s+\w+(?:tion|sion|ment|ance|ence)\b",
    re.I,
)
VAGUE = re.compile(r"\b(?:etc\.?|and so on|as needed|appropriate|appropriately|relevant|various|properly|accordingly)\b", re.I)
SHOULD = re.compile(r"\bshould\b", re.I)


def sentences(text: str) -> list[str]:
    result: list[str] = []
    for line in text.splitlines():
        clean = line.lstrip("# ").strip()
        if clean:
            result.extend(part.strip() for part in re.split(r"(?<=[.!?])\s+", clean) if part.strip())
    return result


def lint(text: str, max_words: int = MAX_WORDS) -> list[str]:
    issues: list[str] = []
    for number, sentence in enumerate(sentences(text), 1):
        count = len(WORD.findall(sentence))
        short = sentence if len(sentence) <= 70 else sentence[:67] + "..."
        if count > max_words:
            issues.append(f"{number}: sentence-length {count} words (max {max_words}): {short}")
        if PASSIVE.search(sentence):
            issues.append(f"{number}: passive-voice: {short}")
        if NOMINAL.search(sentence):
            issues.append(f"{number}: nominalization: {short}")
        if VAGUE.search(sentence):
            issues.append(f"{number}: vague-word: {short}")
        if SHOULD.search(sentence):
            issues.append(f"{number}: ambiguous-should: {short}")
    return issues


if __name__ == "__main__":
    text = Path(sys.argv[1]).read_text(encoding="utf-8")
    issues = lint(text)
    print("\n".join(issues) if issues else "Plain language OK")
    raise SystemExit(1 if issues else 0)
```

Отредактированный черновик (`after.txt`) проходит линтер и сохраняет каждый факт:

```text
# Delete a workspace

An administrator can delete a workspace after the team archives its projects. The deletion removes the projects and their history permanently.

Before you start, export the projects you want to keep. Keep the export until the deletion is complete.

Open the workspace menu and select Delete. Confirm the workspace name and wait for the confirmation email.
```

Что каждое правило значит на практике:

```text
sentence-length   over 25 words: split at "and", "which" or "because"; procedures aim for 20
passive-voice     "is/are/was/were/be/been/being + -ed": name the actor and use the active verb
nominalization    "make a selection", "perform an export": use the verb ("select", "export")
vague-word        "appropriate", "various", "as needed", "etc.": write the exact option or limit
ambiguous-should  "should": write "must" for a requirement, "can" for a capability, or an imperative
The linter is a first pass for patterns, not a judge of meaning: keep product terms, warnings and facts.
```

## По шагам
1. Определите читателя, задачу и цену ошибки; до правки выпишите предупреждения и обязательные термины в защитный список.
2. Прогоните линтер по черновику и исправляйте находки от первого предложения к последнему, по одному правилу за раз.
3. Перепишите пассивные предложения: спросите «кто это делает?»; если ответ важен — сделайте его подлежащим, если нет — оставьте исключение.
4. Замените номинализации глаголами, а размытые слова — точным вариантом, числом или списком.
5. Проверьте структуру инструкции: цель сначала, предпосылки до первого шага, одно действие на нумерованный пункт, предупреждения перед защищаемым действием.
6. Прочитайте результат вслух и сверьте с защитным списком: ни один факт, единица, предупреждение или юридическая фраза не потеряны.
7. Сохраните пару `before.txt` и `after.txt` в изменении, чтобы ревьюер видел, что и почему изменилось.

## Валидация
- Линтер завершается с кодом 1 на первом черновике и сообщает `sentence-length`, `passive-voice`, `nominalization`, `ambiguous-should` и `vague-word`; на отредактированном черновике — код 0 и `Plain language OK`.
- `lint()` принимает свой `max_words` для команд, которые держат более строгий лимит в 20 слов для инструкций, и ни одно предложение отредактированного черновика не длиннее 25 слов.
- Проход вслух подтверждает, что отредактированный текст сохраняет все факты, числа, предупреждения и определённые термины из защитного списка.
- Линтер — детерминированная проверка шаблонов, а не сертификация доступности или читабельности; он не судит, правдив ли текст и полон ли он.

## Решение проблем
- Нужный термин продукта срабатывает на `vague-word` или `nominalization`: оставьте термин, добавьте строку в allowlist в своей копии регулярного выражения и объясните почему; никогда не ослабляйте правило для всего остального.
- Флаг пассива срабатывает на прилагательное («the form is completed»): воспринимайте вывод линтера как повод для ревью, а не приказ, и оставляйте настоящие исключения с комментарием.
- После правки текст читается как телеграмма: сохраняйте артикли и связки, нужные читателю; понятный не значит обрубленный.
- Инструкция всё ещё не проходит после сокращения: проверьте, что в каждом нумерованном шаге ровно одно действие, а предпосылки не спрятаны в середине.
- Переводчики жалуются на неоднозначность: исправляйте исходник, а не перевод — одно слово на понятие и явные «must»/«can».

## Первоисточники
- [ASD-STE100 Simplified Technical English](https://www.asd-ste100.org/) · [Write plain language (GOV.UK)](https://www.gov.uk/guidance/content-design/writing-for-gov-uk)
- [plainlanguage.gov: guidelines and checklists](https://www.plainlanguage.gov/guidelines/) · [Federal Plain Language Guidelines](https://www.plainlanguage.gov/guidelines/)
- [W3C/WAI: Writing for Web Accessibility](https://www.w3.org/WAI/tips/writing/) · [Microsoft Writing Style Guide](https://learn.microsoft.com/en-us/style-guide/welcome/)
