---
name: supply-chain
description: "Укрепляйте цепочку поставки зависимостей и сборки: закреплённые хеши, lock-файлы, неизменяемые CI-экшены, SBOM и провенанс — с аудитором requirements."
category: security
tags: [security, supply-chain, dependencies, lockfile, sbom, slsa, provenance, ci, audit]
models: [sonnet, opus, gpt-6, gemini-3, glm-5]
version: 1.0.0
created: 2026-12-21
updated: 2026-12-21
language: ru
original: supply-chain
author: ssrjkk
---

# Цепочка поставки ПО

> Ваш продукт — это каждая зависимость, каждый шаг сборки и каждый экшен, который вы не писали, — и атакующему нужен только один из них.

## Быстрый старт
1. Найдите файл, который реально ставит зависимости при деплое: `requirements.txt`, lock-файл, `package.json` или CI-workflow.
2. Прогоните аудитор requirements из раздела «Примеры» по deploy-файлу; почините диапазоны версий, отсутствующие хеши, лишние индексы, editable-установки и изменяемые источники.
3. Идите дальше: lock-файлы везде, CI-экшены, закреплённые по SHA коммита, токены с минимальными правами, SBOM на релиз и провенанс для публикуемых артефактов.

## Когда использовать
- Когда добавляете или обновляете зависимости, реестр пакетов, шаг сборки или GitHub Action.
- Когда готовите релизный конвейер или отвечаете на опросник безопасности про SBOM, провенанс и dependency review.
- Когда деплой ставит зависимости через `pip install -r requirements.txt` без хешей или `npm install` вместо `npm ci`.
- Для секретов в коде и CI используйте `security/secrets-management`; для уязвимостей приложений — `security/owasp-web-security`; для HTTP-заголовков — `security/security-headers`.

## Лучшие практики
- **Закрепляйте всё, что доходит до продакшена.** Python: `name==version` с `--hash=sha256:…` в скомпилированном lock-файле и `pip install --require-hashes --no-deps -r requirements.txt`. Node: закоммиченный `package-lock.json` и `npm ci`. Go: `go.sum` с `-mod=readonly`. Rust: `Cargo.lock` с `--locked`. Диапазоны (`>=`, `^`, `~=`) — для разработки, а не для deploy-лока.
- **Никаких лишних индексов, trusted-host и editable-установок в деплое.** `--extra-index-url` и `--find-links` открывают dependency confusion; `--trusted-host` отключает проверку TLS; `-e .` и локальные пути делают сборку невоспроизводимой. Один HTTPS-индекс, точные версии, проверенные хеши.
- **Изменяемые ссылки — это чёрный ход.** Прямые URL должны закреплять 40-символьный SHA коммита или архив с `#sha256=`; `@main`, `latest` и теги может подвинуть любой владелец репозитория.
- **Закрепляйте CI-экшены по SHA коммита.** `uses: owner/action@<40-char-sha> # v4.1.2`; тег изменяем. Держите `permissions: {}` на уровне workflow и выдавайте минимум на задачу, особенно для `pull_request_target` и workflow с секретами.
- **Генерируйте и храните SBOM.** CycloneDX или SPDX на каждый релиз, рядом с артефактом; именно он позволяет за минуты ответить «нас это затронуло?», когда случится очередной инцидент.
- **Провенанс и подпись для публикуемого.** Собирайте в CI из тегированного коммита, публикуйте с npm provenance, аттестациями PyPI или подписями Sigstore/cosign, и пусть потребители проверяют, что артефакт вышел из вашего конвейера, а не с ноутбука.
- **Следите за тайпсквоттингом и захватами пакетов.** Перед добавлением зависимости проверьте точное имя пакета, мейнтейнеров, историю релизов и число загрузок; предпочитайте меньше хорошо поддерживаемых пакетов; осторожно с post-install скриптами (`npm ci --ignore-scripts`, где возможно).
- **Автоматизируйте скучное.** Dependency review в pull request, `pip-audit`/`npm audit`/Dependabot или Renovate с групповыми обновлениями, OpenSSF Scorecard для критичных зависимостей и задача, запускающая этот аудитор по deploy-локу.
- **Готовьте план реакции.** Знайте, какие версии где задеплоены, как пересобрать из исходников и как пропатчить или откатиться в рамках SLA; уязвимость, которую нельзя найти в продакшене, — это отложенный инцидент.

## Зависимости
Для аудитора нужен Python 3.10+ и никаких пакетов. `pip`, `npm` и другие пакетные менеджеры нужны только для генерации настоящих lock-файлов.

## Примеры

Аудитор читает deploy-файл requirements и завершается с кодом 1 на каждой найденной проблеме:

```python
from pathlib import Path
import re
import sys

PINNED = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]*(\[[A-Za-z0-9,._-]+\])?==[^\s;=]+$")
HASH = re.compile(r"--hash=sha256:[0-9a-f]{64}\b")
COMMIT = re.compile(r"@[0-9a-f]{40}\b")
ARCHIVE = re.compile(r"#sha256=[0-9a-f]{64}\b")


def audit(text: str) -> list[str]:
    problems: list[str] = []
    for number, raw in enumerate(text.splitlines(), 1):
        line = raw.split(" #", 1)[0].strip()
        if not line or line.startswith("#"):
            continue
        if line.startswith(("-e ", "--editable")):
            problems.append(f"{number}: editable-install remove editable or local installs from a deploy lock file")
            continue
        if line.startswith("--trusted-host"):
            problems.append(f"{number}: trusted-host remove --trusted-host; TLS verification must stay on")
            continue
        if line.startswith(("--extra-index-url", "--find-links", "-f ")):
            problems.append(f"{number}: extra-index avoid extra indexes: they enable dependency confusion")
            continue
        if line.startswith(("--index-url", "-i ")):
            if "https://" not in line:
                problems.append(f"{number}: index-url use an https index URL")
            continue
        if line.startswith("-"):
            problems.append(f"{number}: option unexpected option {line.split()[0]}")
            continue
        if " @ " in line:
            if "https://" not in line or not (COMMIT.search(line) or ARCHIVE.search(line)):
                problems.append(f"{number}: mutable-source pin direct references to https URLs with a 40-character commit hash or #sha256=")
            continue
        if line.startswith(("./", "../", "/", "http://", "file:")):
            problems.append(f"{number}: mutable-source install from an index or a pinned https URL, not a local path")
            continue
        spec = line.split()[0]
        if not PINNED.fullmatch(spec):
            problems.append(f"{number}: unpinned pin exact versions with == and no range operators: {spec}")
        if not HASH.search(line):
            problems.append(f"{number}: missing-hash add --hash=sha256:... so pip can run with --require-hashes: {spec}")
    return problems


if __name__ == "__main__":
    problems = audit(Path(sys.argv[1]).read_text(encoding="utf-8"))
    print("\n".join(problems) if problems else "Requirements OK")
    raise SystemExit(1 if problems else 0)
```

Типичный слабый deploy-файл (`requirements-weak.txt`): восемь находок — диапазоны, отсутствующие хеши, ссылка на ветку, editable-установка, доверенный хост и лишний индекс.

```text
# requirements.txt used for deploys
requests>=2.31
flask==3.0.0
internal-tools @ git+https://github.com/acme/internal-tools.git@main
-e ./local-pkg
--trusted-host pypi.example.com
--extra-index-url http://mirror.example.com/simple
numpy==2.1.0 --hash=sha256:abc123
```

Укреплённый deploy-лок (`requirements-strong.txt`): один HTTPS-индекс, точные версии, хеши, маркер окружения и неизменяемые прямые ссылки.

```text
# Deploy lock file. Install with: pip install --require-hashes --no-deps -r requirements.txt
--index-url https://pypi.org/simple
flask==3.0.0 --hash=sha256:1111111111111111111111111111111111111111111111111111111111111111
numpy==2.1.0 --hash=sha256:2222222222222222222222222222222222222222222222222222222222222222
requests==2.32.3 --hash=sha256:3333333333333333333333333333333333333333333333333333333333333333
tomli==2.0.1 ; python_version < "3.11" --hash=sha256:4444444444444444444444444444444444444444444444444444444444444444
internal-tools @ https://files.example.com/internal_tools-1.0.0-py3-none-any.whl#sha256=5555555555555555555555555555555555555555555555555555555555555555
```

Более широкий чек-лист, который покрывает skill помимо одного файла:

```text
pins        exact versions + hashes in deploy locks (pip --require-hashes, npm ci, go -mod=readonly, cargo --locked)
sources     one HTTPS index; no extra-index-url, find-links, trusted-host, editable or local paths
references  direct URLs pinned by 40-char commit hash or #sha256=; never @main, tags or "latest"
ci          actions pinned by commit SHA; permissions: {} at top; minimal per-job tokens; no secrets on pull_request_target
sbom        CycloneDX or SPDX per release, stored with the artifact
provenance  build in CI from a tag; npm provenance, PyPI attestations or Sigstore signatures
hygiene     verify names against typosquatting; review post-install scripts; dependency review on PRs
```

## По шагам
1. Проведите инвентаризацию всех мест, где зависимости попадают в продакшен: lock-файлы, Dockerfile, CI-workflow, шаги сборки serverless и настройки реестров.
2. Прогоните аудитор по каждому deploy-файлу requirements; почините диапазоны, отсутствующие хеши, лишние индексы, trusted-host и editable-установки.
3. Перегенерируйте lock-файлы с хешами (`pip-compile --generate-hashes`, `pip download` + хеши, `npm install --package-lock-only`) и переведите установку на `--require-hashes --no-deps` или `npm ci`.
4. Закрепите каждый CI-экшен по SHA коммита, задайте `permissions: {}` на уровне workflow с минимальными правами на задачу и проверьте триггеры, открывающие доступ к секретам.
5. Добавьте в конвейер dependency review, шаг аудита и генерацию SBOM; храните SBOM и провенанс рядом с релизным артефактом.
6. Перед добавлением новой зависимости проверьте точное имя, мейнтейнеров, историю релизов и install-скрипты; предпочитайте меньше пакетов.
7. Отрепетируйте инцидент: возьмите известную уязвимую версию, найдите её по SBOM, пропатчьте и передеплойте в пределах целевого времени.

## Валидация
- Аудитор завершается с кодом 1 на слабом файле с восемью находками: `unpinned`, `missing-hash`, `mutable-source`, `editable-install`, `trusted-host` и `extra-index`; на укреплённом файле — код 0 и `Requirements OK`.
- Каждый deploy-файл requirements в репозитории проходит аудитор в CI, а установка идёт с `--require-hashes --no-deps` (или эквивалентом замороженной установки в своей экосистеме).
- CI-workflow закрепляют сторонние экшены 40-символьным SHA коммита и объявляют минимальные `permissions`.
- У релизного артефакта есть SBOM и провенанс или подпись, а репетиция из шага 7 нашла и пропатчила известную уязвимую версию.
- Аудитор проверяет один формат requirements; он не заменяет сканирование уязвимостей, ревью lock-файлов npm, Go или Rust и аудит системы сборки.

## Решение проблем
- `pip install --require-hashes` отклоняет требование: каждая транзитивная зависимость тоже должна быть закреплена с хешем; генерируйте весь lock-файл, а не подмножество.
- Приватному пакету нужен другой индекс: разместите его на том же индексе или отзеркальте за одним HTTPS-индексом с хешами; не добавляйте `--extra-index-url` в надежде, что имена не совпадут.
- CI ломается после закрепления экшенов по SHA: держите версию в комментарии (`@<sha> # v4.1.2`) и обновляйте SHA вместе с тегом через Dependabot или Renovate.
- `npm ci --ignore-scripts` ломает нативный пакет: разрешите скрипты только конкретному пакету (инструменты `allow-scripts` для npm) или пересоберите его отдельным контролируемым шагом; не включайте скрипты для всего сразу.
- В SBOM нет пакетов ОС: сгенерируйте второй SBOM для образа контейнера (например, Syft) и храните оба с релизом.
- Зависимость нельзя пропатчить в рамках SLA: уберите функцию, которой нужен пакет, или изолируйте её за границей и задокументируйте остаточный риск.

## Первоисточники
- [SLSA: supply-chain levels for software artifacts](https://slsa.dev/) · [OpenSSF Scorecard](https://github.com/ossf/scorecard)
- [pip: secure installs and hash-checking mode](https://pip.pypa.io/en/stable/topics/secure-installs/) · [CycloneDX SBOM standard](https://cyclonedx.org/) · [SPDX](https://spdx.dev/)
- [OWASP: Vulnerable Dependency Management Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Vulnerable_Dependency_Management_Cheat_Sheet.html)
- [GitHub Docs: security hardening for GitHub Actions](https://docs.github.com/en/actions/security-for-github-actions/security-guides/security-hardening-for-github-actions) · [npm provenance](https://docs.npmjs.com/generating-provenance-statements) · [PyPI attestations](https://docs.pypi.org/attestations/)
