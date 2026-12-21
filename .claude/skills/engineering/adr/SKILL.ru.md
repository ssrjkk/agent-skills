---
name: adr
description: "Пишите и проверяйте архитектурные решенческие записи (ADR): нумерованные файлы, жизненный цикл статусов, ссылки на замену, обязательные разделы и даты — с валидатором."
category: engineering
tags: [adr, architecture, documentation, decision-record, governance, engineering, lint]
models: [sonnet, opus, gpt-6, gemini-3, glm-5]
version: 1.0.0
created: 2026-12-21
updated: 2026-12-21
language: ru
original: adr
author: ssrjkk
---

# Архитектурные решенческие записи (ADR)

> Код показывает, что вы построили. ADR объясняет почему, чем вы пожертвовали и что заставило бы вас передумать.

## Быстрый старт
1. Создайте `adr/` в репозитории и сохраните валидатор из раздела «Примеры» как `adr_lint.py`.
2. Скопируйте шаблон: `NNNN-kebab-title.md` с нумерованным `# NNNN Title`, `- Status:`, `- Date:` и четырьмя разделами — Context, Decision, Consequences, Alternatives considered.
3. Запустите `python adr_lint.py adr`; исправьте все находки и откройте ADR как pull request, чтобы решение ревьюилось как код.

## Когда использовать
- Когда команда принимает решение, которое дорого откатить: стиль архитектуры, выбор базы или очереди, фреймворка, модели аутентификации, хранения данных, «сделать или купить».
- Когда одни и те же споры возвращаются, потому что никто не помнит, что решили и почему.
- Когда новые инженеры или аудиторы спрашивают «почему так построено?».
- Для самой архитектуры используйте `engineering/clean-architecture`; для практики ревью — `engineering/code-review`.

## Лучшие практики
- **Одно решение на запись.** Если в заголовке нужно «и» — разделите. ADR — это одна-две страницы, которые будущий коллега прочитает за пять минут.
- **Пишите четыре раздела честно.** Context: силы, ограничения и числа на тот момент. Decision: одно предложение в активном залоге («We use…»). Consequences: что стало проще и что сложнее, включая принятые издержки. Alternatives considered: реальные варианты и почему каждый проиграл — именно этот раздел останавливает повторные споры.
- **Записи неизменяемы.** Исправляйте опечатки, но никогда не переписывайте принятое решение. Изменённое решение — это новый ADR, который заменяет старый; старый получает `Status: superseded by NNNN`, а новый указывает `- Supersedes: NNNN`.
- **Используйте жизненный цикл статусов.** `proposed` на ревью, затем `accepted` или `rejected`; позже `deprecated`, `amended by NNNN` или `superseded by NNNN`. Валидатор не пропустит замену, если две записи противоречат друг другу.
- **Нумеруйте последовательно и никогда не переиспользуйте номера.** Файлы — `NNNN-kebab-case.md`, номера с 0001 без пропусков, удалённый номер ADR больше никому не выдаётся. Перенумеровать черновик до merge можно; после merge это история.
- **Храните записи рядом с кодом и ревьюйте их в pull request.** `adr/` или `docs/adr/` в том же репозитории; ссылайтесь на номер ADR в PR, сообщении коммита или комментарии кода рядом с затронутым модулем.
- **Записывайте отклонённые варианты с причинами.** «Мы выбрали X вместо Y, потому что Z» — дорогое знание; без него тот же спор начнётся через полгода.
- **Не документируйте лишнее.** Линтеру или переименованию переменной ADR не нужен. Выберите порог (например: затрагивает больше одной команды, дороже спринта на откат или меняет публичный контракт) и применяйте его последовательно.
- **Проверяйте набор в CI.** Валидатор проверяет нумерацию, заголовки, статусы, даты, обязательные секции, пустые секции и ссылки замены на каждом pull request.

## Зависимости
Для валидатора нужен Python 3.10+ и никаких пакетов. Другие инструменты не требуются.

## Примеры

Запись `0001` — решение вообще вести ADR (`adr/0001-record-architecture-decisions.md`):

```markdown
# 0001 Record architecture decisions

- Status: accepted
- Date: 2026-12-10

## Context
Architecture choices were discussed in chat and lost after a few months.

## Decision
We record every significant decision as a numbered ADR in `adr/`.

## Consequences
Decisions have an owner, a date and a status; changing one means superseding it.

## Alternatives considered
A wiki page: no review trail. Nothing: cheaper, but unsearchable.
```

Запись `0002` — принятое позже решение (`adr/0002-use-shared-postgres-cache.md`):

```markdown
# 0002 Use a shared Postgres cache for reporting

- Status: accepted
- Date: 2026-12-14

## Context
The reporting worker reads report results from a shared PostgreSQL cache table.

## Decision
Use a shared PostgreSQL table as the reporting cache.

## Consequences
Every report query pays a network hop; cache growth needs a cleanup job.

## Alternatives considered
SQLite: local, but harder to share between workers. No cache: simpler, slower.
```

Запись `0004` — черновик, нарушающий четыре правила (`adr/0004-use-sqlite-for-local-cache.md`):

```markdown
# Use SQLite for the local cache

- Status: accepted
- Date: 2026-12-18
- Supersedes: 0002

## Context
The reporting worker needs a local, rebuildable cache; network hops to the shared cache dominate report time.

## Decision
Use SQLite files for the reporting cache and drop the shared PostgreSQL cache.

## Consequences
The cache is disposable and local; each worker rebuilds its own copy.
```

Валидатор, `adr_lint.py`: код выхода 1 перечисляет каждую находку; чистый каталог печатает `ADRs OK`.

```python
from pathlib import Path
import re
import sys

NAME = re.compile(r"^(\d{4})-[a-z0-9]+(?:-[a-z0-9]+)*\.md$")
STATUS = re.compile(r"^(proposed|accepted|rejected|deprecated|superseded by \d{4}|amended by \d{4})$")
DATE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
SECTIONS = ("Context", "Decision", "Consequences", "Alternatives considered")


def parse(path: Path) -> dict:
    lines = path.read_text(encoding="utf-8").splitlines()
    title = next((line[2:].strip() for line in lines if line.startswith("# ")), "")
    meta: dict[str, str] = {}
    sections: dict[str, list[str]] = {}
    current: str | None = None
    for line in lines:
        meta_match = re.match(r"^- ([A-Za-z ]+):\s*(.*)$", line)
        if meta_match:
            meta[meta_match[1].strip().lower()] = meta_match[2].strip()
        elif line.startswith("## "):
            current = line[3:].strip()
            sections[current] = []
        elif current is not None:
            sections[current].append(line.strip())
    return {"title": title, "meta": meta, "sections": sections}


def lint(folder: Path) -> list[str]:
    problems: list[str] = []
    records: dict[str, dict] = {}
    for path in sorted(folder.iterdir()):
        if not path.is_file() or path.suffix != ".md":
            continue
        match = NAME.fullmatch(path.name)
        if not match:
            if path.name[:1].isdigit():
                problems.append(f"{path.name}: filename: use NNNN-kebab-case.md")
            continue
        number = match[1]
        record = parse(path)
        records[number] = record
        if not record["title"].startswith(f"{number} "):
            problems.append(f'{number}: title: heading must start with "{number} "')
        status = record["meta"].get("status", "")
        if not STATUS.fullmatch(status):
            problems.append(f"{number}: status: invalid or missing Status ({status or 'empty'})")
        if not DATE.fullmatch(record["meta"].get("date", "")):
            problems.append(f"{number}: date: use YYYY-MM-DD")
        for section in SECTIONS:
            if section not in record["sections"]:
                problems.append(f"{number}: missing-section ## {section}")
            elif not any(line for line in record["sections"][section]):
                problems.append(f"{number}: empty-section ## {section}")
    expected = 1
    for number in sorted(records):
        while expected < int(number):
            problems.append(f"sequence: missing ADR {expected:04d}")
            expected += 1
        expected = int(number) + 1
    for number, record in sorted(records.items()):
        superseded = record["meta"].get("supersedes", "")
        for target in (part.strip() for part in superseded.split(",") if part.strip()):
            other = records.get(target)
            if other is None:
                problems.append(f"{number}: supersession: supersedes missing ADR {target}")
            elif other["meta"].get("status") != f"superseded by {number}":
                problems.append(f'{number}: supersession: supersedes {target}, so {target} status must be "superseded by {number}"')
        status = record["meta"].get("status", "")
        if status.startswith("superseded by "):
            newer = status.removeprefix("superseded by ")
            other = records.get(newer)
            listed = [part.strip() for part in other["meta"].get("supersedes", "").split(",")] if other else []
            if other is None or int(newer) <= int(number) or number not in listed:
                problems.append(f"{number}: supersession: status says superseded by {newer}, but {newer} does not supersede it")
    return problems


if __name__ == "__main__":
    problems = lint(Path(sys.argv[1]))
    print("\n".join(problems) if problems else "ADRs OK")
    raise SystemExit(1 if problems else 0)
```

Что валидатор печатает для трёх файлов выше и какие исправления делают набор проходящим:

```text
0004: title: heading must start with "0004 "
0004: missing-section ## Alternatives considered
sequence: missing ADR 0003
0004: supersession: supersedes 0002, so 0002 status must be "superseded by 0004"

Fix: rename the file to 0003-use-sqlite-for-local-cache.md, start the heading with "# 0003 ",
add "## Alternatives considered" with at least one line, and set 0002 Status to "superseded by 0003".
Second run: ADRs OK
```

## По шагам
1. Проверьте, проходит ли решение ваш порог для ADR; если нет — напишите комментарий в pull request.
2. Возьмите следующий свободный номер; никогда не переиспользуйте номер после merge. Создайте `adr/NNNN-kebab-title.md` по шаблону.
3. Напишите Context с ограничениями и числами на сегодня, а не замаскированное решение.
4. Напишите Decision одним предложением в активном залоге; добавьте ключевые детали реализации, которых должна держаться команда.
5. Перечислите Consequences: выгоды, издержки, риски и последующую работу; затем Alternatives considered с причиной, почему каждый вариант проиграл.
6. Поставьте `- Status: proposed`, откройте pull request и после ревью переведите в `accepted` или `rejected`.
7. Когда более позднее решение заменяет это, напишите новый ADR с `- Supersedes: NNNN` и в том же изменении обновите старую запись на `superseded by NNNN`.
8. Запускайте `python adr_lint.py adr` в CI, чтобы нумерация, секции и ссылки замены оставались согласованными.

## Валидация
- `python adr_lint.py adr` завершается с кодом 1 на наборе черновиков и четырьмя находками: префикс заголовка `0004`, пропущенная секция `Alternatives considered`, пропущенный ADR `0003` в последовательности и несовпадение замены с `0002`.
- После перечисленных исправлений та же команда завершается с кодом 0 и печатает `ADRs OK`; каждая заменённая запись указывает на существующий более новый ADR, который перечисляет её в `- Supersedes:`.
- Имена файлов соответствуют `NNNN-kebab-case.md`, номера начинаются с `0001` без пропусков, статусы — из допустимого набора, даты — ISO `YYYY-MM-DD`.
- Валидатор проверяет форму и перекрёстные ссылки, а не качество текста: ревьюер всё равно подтверждает, что контекст честный, а альтернативы настоящие.

## Решение проблем
- В принятом ADR есть ошибка: опечатки правьте на месте; для изменившегося решения пишите новый ADR, заменяющий старый, вместо правки истории.
- Проверка последовательности падает после удаления черновика: перенумеруйте неслитые черновики или оставьте ADR-надгробие со `Status: rejected` и причиной в одну строку; никогда не переиспользуйте номер после merge.
- Появилась ошибка замены: пара должна быть согласована — новый ADR перечисляет `- Supersedes: NNNN`, старый имеет `- Status: superseded by NNNN`, а NNNN новее старого номера.
- Валидатор отклоняет статус: используйте один из `proposed`, `accepted`, `rejected`, `deprecated`, `superseded by NNNN`, `amended by NNNN`; свободные статусы ломают проверки жизненного цикла.
- В каталоге `adr/` лежит README или шаблон: валидатор игнорирует markdown-файлы, чьи имена не начинаются с цифры.
- Команда считает ADR бюрократией: снижайте количество, а не качество — записывайте только необратимые решения и держите каждое на одной странице.

## Первоисточники
- [Michael Nygard: Documenting architecture decisions](https://cognitect.com/blog/2011/11/15/documenting-architecture-decisions) · [ADR GitHub organization](https://adr.github.io/)
- [MADR: Markdown architectural decision records](https://adr.github.io/madr/) · [Thoughtworks: lightweight architecture decision records](https://www.thoughtworks.com/radar/techniques/lightweight-architecture-decision-records)
- [AWS Prescriptive Guidance: architectural decision records](https://docs.aws.amazon.com/prescriptive-guidance/latest/architectural-decision-records/adr-process.html) · [Microsoft Azure Well-Architected: maintain an architecture decision record](https://learn.microsoft.com/en-us/azure/well-architected/architect-role/architecture-decision-record)
