---
name: release-versioning
description: "Версионируйте релизы по SemVer из Conventional Commits: разбирайте темы коммитов, выбирайте повышение версии, генерируйте changelog для пользователей и не пропускайте breaking changes без major."
category: engineering
tags: [release, semver, changelog, conventional-commits, versioning, automation, engineering]
models: [sonnet, opus, gpt-6, gemini-3, glm-5]
version: 1.0.0
created: 2026-12-21
updated: 2026-12-21
language: ru
original: release-versioning
author: ssrjkk
---

# Версионирование релизов

> Номер версии — обещание совместимости. Пусть следующую версию выбирает журнал коммитов — механически, а не по настроению.

## Быстрый старт
1. Пишите темы коммитов как Conventional Commits (`feat(scope): …`, `fix: …`, `feat!: …`) и помечайте breaking changes через `!` или футер `BREAKING CHANGE:`.
2. Сохраните темы коммитов с прошлого тега в `commits.txt` и запустите `python release_bump.py 1.4.2 commits.txt`; скрипт напечатает следующую версию SemVer и секцию changelog.
3. Ставьте тег `vX.Y.Z` на коммит, из которого собираете артефакт, держите версию в одном источнике правды и встройте шаг повышения в CI.

## Когда использовать
- Когда публикуете библиотеку, CLI, API, сервис или приложение, а потребители зависят от номеров версий.
- Когда release notes собирают вручную в последний момент и каждый раз забывают breaking change.
- Когда версия лежит в нескольких файлах и один из них уже отстал.
- Для механики тегов и веток смотрите `engineering/git-workflow`; для решения, что именно изменилось, — `engineering/adr`; о том, как читаются заметки, — `communications/no-slop-writing`.

## Лучшие практики
- **SemVer — это контракт.** `MAJOR.MINOR.PATCH`: несовместимое изменение публичного API повышает MAJOR, обратно совместимая функция — MINOR, обратно совместимое исправление — PATCH. Пре-релизы добавляют суффикс (`1.5.0-rc.1`); метаданные сборки (`+build.7`) на старшинство не влияют.
- **До 1.0 честно говорите о нестабильности.** В `0.y.z` может измениться что угодно; потребители фиксируют точную версию и считают MINOR-повышения потенциально ломающими. `1.0.0` — момент, когда вы обещаете стабильность публичного API.
- **Conventional Commits делают журнал машиночитаемым.** `type(scope)!: subject` с типами `feat`, `fix`, `perf`, `docs`, `refactor`, `test`, `build`, `ci`, `chore`; `!` в заголовке или футер `BREAKING CHANGE:` помечает breaking change; тема в повелительном наклонении, со строчной буквы, одно логическое изменение на коммит. Линтуйте сообщения коммитов в CI, чтобы релиз-инструмент мог им доверять.
- **Повышайте по самому старшему правилу, а не по количеству.** Есть breaking change → major; иначе есть `feat` → minor; иначе есть `fix` или `perf` → patch; одни только `docs`, `chore`, `refactor`, `test`, `ci`, `build` релиз не запускают. Много исправлений всё равно повышают patch один раз.
- **Версией владеет релиз-инструмент.** Повышайте версию в CI от прошлого тега, а не в feature pull request; держите версию в одном источнике правды (`pyproject.toml`, `package.json`), записывайте её в релизном коммите и ставьте тег `vX.Y.Z` на собираемый коммит.
- **Changelog для людей, а не для git.** Группируйте по Breaking changes, Features, Fixes и Performance; переписывайте темы в пользовательские формулировки со scope («parser: support aliases»), ссылайтесь на issue или pull request и добавляйте заметку о миграции к каждой breaking-записи.
- **Сначала deprecated, потом удаление.** Объявите, предупреждайте минимум один minor-релиз и удаляйте в следующем major с разделом миграции в заметках. Breaking change, спрятанный под `refactor:` или `fix:`, — провал ревью: инструмент видит только маркеры, а ревьюеры должны видеть изменение.
- **Хотфиксы ветвятся от тега.** Патчите выпущенную линию, ставьте тег нового patch, затем вливайте вперёд в основную ветку; никогда не подменяйте артефакт под существующей версией.
- **Проверяйте артефакт.** После публикации убедитесь, что установленный пакет сообщает версию тега, а тег указывает на собранный коммит; неизменяемый артефакт под переставленным тегом — проблема цепочки поставки (см. `security/supply-chain`).

## Зависимости
Python 3.10+ и никаких пакетов для примера. Для настоящей автоматизации нужен репозиторий с Conventional Commit и CI или релизный скрипт.

## Примеры

Темы коммитов с прошлого тега (`commits.txt`): одно breaking-изменение, одна функция, одно исправление, одно изменение производительности и два коммита без пользовательского эффекта:

```text
feat(parser): support aliases for repeatable flags
fix: handle an empty config file without crashing
docs: update the install guide
chore: bump dev dependencies
feat!: drop Python 3.8 support
perf(search): cache the token index per request
```

Релизный помощник `release_bump.py`: разбирает темы, выбирает следующую версию по самому старшему правилу и печатает сгруппированный changelog; неконвенциональные строки считаются и пропускаются.

```python
from pathlib import Path
import re
import sys

PATTERN = re.compile(r"^(?P<type>[a-z]+)(?:\((?P<scope>[^)]+)\))?(?P<breaking>!)?: (?P<subject>.+)$")
SEMVER = re.compile(r"^(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)$")
SECTIONS = (("Breaking changes", "breaking"), ("Features", "feat"), ("Fixes", "fix"), ("Performance", "perf"))


def parse_commits(text: str) -> tuple[list[dict], list[str]]:
    """Split a commit subject log into conventional commits and skipped lines."""
    commits: list[dict] = []
    skipped: list[str] = []
    for line in text.splitlines():
        if not line.strip() or line.startswith("#"):
            continue
        match = PATTERN.match(line.strip())
        if match is None:
            skipped.append(line.strip())
            continue
        commit = match.groupdict()
        commit["breaking"] = bool(commit["breaking"])
        commits.append(commit)
    return commits, skipped


def bump(current: str, commits: list[dict]) -> tuple[str, str]:
    """Choose the next semantic version: breaking -> major, feat -> minor, fix/perf -> patch."""
    match = SEMVER.match(current)
    if match is None:
        raise ValueError(f"not a semantic version: {current}")
    major, minor, patch = (int(part) for part in match.groups())
    if any(commit["breaking"] for commit in commits):
        return f"{major + 1}.0.0", "major"
    if any(commit["type"] == "feat" for commit in commits):
        return f"{major}.{minor + 1}.0", "minor"
    if any(commit["type"] in ("fix", "perf") for commit in commits):
        return f"{major}.{minor}.{patch + 1}", "patch"
    return current, "none"


def changelog(version: str, commits: list[dict]) -> list[str]:
    """Group user-facing entries by kind; docs, chores and refactors stay out of the release notes."""
    lines = [f"## {version}"]
    for title, kind in SECTIONS:
        if kind == "breaking":
            entries = [commit for commit in commits if commit["breaking"]]
        else:
            entries = [commit for commit in commits if not commit["breaking"] and commit["type"] == kind]
        if not entries:
            continue
        lines.append(f"### {title}")
        for commit in entries:
            scope = f"{commit['scope']}: " if commit["scope"] else ""
            lines.append(f"- {scope}{commit['subject']}")
    return lines


if __name__ == "__main__":
    commits, skipped = parse_commits(Path(sys.argv[2]).read_text(encoding="utf-8"))
    next_version, kind = bump(sys.argv[1], commits)
    print(f"current: {sys.argv[1]}")
    print(f"next: {next_version} ({kind})")
    print("\n".join(changelog(next_version, commits)))
    if skipped:
        print(f"skipped non-conventional lines: {len(skipped)}")
```

Что печатает помощник для `python release_bump.py 1.4.2 commits.txt` — major-повышение, breaking-запись первой, а `docs`/`chore` не попадают в заметки:

```text
current: 1.4.2
next: 2.0.0 (major)
## 2.0.0
### Breaking changes
- drop Python 3.8 support
### Features
- parser: support aliases for repeatable flags
### Fixes
- handle an empty config file without crashing
### Performance
- search: cache the token index per request
```

Как выбирается повышение:

```text
commit contains            next version from 1.4.2     example
breaking (! or footer)     2.0.0  major                feat!: drop Python 3.8 support
feat without breaking      1.5.0  minor                feat(parser): support aliases
fix or perf only           1.4.3  patch                fix: handle an empty config file
docs, chore, refactor,     1.4.2  none (no release)     docs, test, ci, build, style
test, ci, build, style
0.y.z caveat               treat minor as major        0.4.2 + feat -> 0.5.0 may break consumers
```

## По шагам
1. Согласуйте публичный API и конвенцию коммитов; добавьте линтер сообщений коммитов в CI для pull request и squash-заголовков.
2. Соберите темы Conventional Commit с прошлого тега; помечайте breaking changes через `!` или футер `BREAKING CHANGE:` в коммите или описании PR.
3. Запустите `python release_bump.py <текущая-версия> commits.txt` и просмотрите сгенерированную секцию: перепишите размытые темы в пользовательские строки, добавьте заметки о миграции для breaking-записей.
4. Обновите версию в единственном источнике правды, закоммитьте релиз, поставьте тег `vX.Y.Z` и соберите артефакт из этого тега.
5. Опубликуйте, проверьте, что установленный артефакт сообщает версию тега, и направьте ссылку changelog на тег.
6. Влейте вперёд или перенесите релизный коммит, чтобы основная ветка и тег никогда не расходились.
7. После инцидента проверьте, не просочилось ли breaking change под `fix:` или `refactor:`; если да — ужесточите чек-лист ревью.

## Валидация
- `python release_bump.py 1.4.2 commits.txt` завершается с кодом 0 и печатает девять задокументированных строк: `next: 2.0.0 (major)`, четыре сгруппированные секции и ни одной записи `docs`/`chore`.
- `bump("1.4.2", …)` возвращает `1.4.2`/`none` для коммитов только с документацией, `1.4.3`/`patch` для fix или perf, `1.5.0`/`minor` для функции и `2.0.0`/`major`, если есть хотя бы один breaking-коммит; некорректная текущая версия вызывает `ValueError`.
- Неконвенциональные строки пропускаются и считаются, а не молча трактуются как fix или feat; changelog перечисляет breaking-записи раньше features, fixes и performance.
- Помощник работает с однострочными темами; breaking change, объявленный только в футере `BREAKING CHANGE:`, нужно перенести в тему или разобрать своим релиз-инструментом до запуска.

## Решение проблем
- Релиз-инструмент пропустил breaking change: его описали только прозой или спрятали под `refactor:`; пометьте через `!` или футер и меняйте привычку ревью API, а не инструмент.
- Два pull request повышают версию по-разному: версия повышается в CI от прошлого тега и никогда в feature-ветках.
- Changelog читается как git log: переписывайте темы в пользовательские формулировки со scope в pull request, а сырую тему оставляйте в коммите.
- Потребитель сломался на patch-релизе: исправление изменило наблюдаемое поведение; откатите его, выпустите как major или задокументируйте, почему старое поведение не входило в контракт.
- Установленный пакет сообщает не ту версию, что тег: сборка не прочитала единственный источник правды или тегнут не тот коммит; почините конвейер и опубликуйте новую версию, никогда не двигайте тег.
- Хотфикс и main расходятся: ветвите хотфиксы от тега и сразу вливайте вперёд; добавьте проверку, что коммит тега — предок main.

## Первоисточники
- [Semantic Versioning 2.0.0](https://semver.org/) · [Conventional Commits 1.0.0](https://www.conventionalcommits.org/en/v1.0.0/)
- [Keep a Changelog 1.1.0](https://keepachangelog.com/en/1.1.0/) · [commitlint](https://commitlint.js.org/)
