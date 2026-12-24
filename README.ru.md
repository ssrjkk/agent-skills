# Agent Skills

[«На полях»: SDK и CLI](docs/margins/README.ru.md) · [Four-arm benchmark / Бенчмарк](docs/MARGINS-BENCHMARK.md)

> **Языки:** [English](README.md) · [Русский](README.ru.md)

Актуальные [модели и условия совместимости](.claude/MODELS.md).

Библиотека из 121 двуязычного навыка в формате Agent Skills: английский `SKILL.md`
и русский `SKILL.ru.md` в каждой директории. Каталог, IT-roadmaps и руководства
опубликованы на отдельном сайте; Python SDK и CLI проверяют структуру, качество
и синхронность данных.

**Сайт:** https://ssrjkk.github.io/agent-skills/  
**Исходники:** https://github.com/ssrjkk/agent-skills

## Попробуй за пять минут

| Задача | С чего начать |
| --- | --- |
| Понять пользу навыка | [Найди ошибку оплаты доставки](https://ssrjkk.github.io/agent-skills/academy/qa.ru.html), затем открой [навык pytest](.claude/skills/qa/pytest/SKILL.ru.md). Установка и аккаунт не нужны. |
| Запустить пример у себя | Из проверенной копии репозитория выполни `python examples/first-skill/run.py`. [Пример](examples/first-skill/README.md) без зависимостей показывает ошибку на пороге и три успешные проверки после исправления. |
| Примерить навык, не меняя настройки агента | После установки SDK из этой копии: `agent-skills search pytest`, затем `agent-skills export --name pytest --target portable-pytest-ru --language ru`. Просмотри `SKILL.md`, прежде чем переносить их в каталог агента. |

Навык — это инструкция, а не отдельная модель или готовая интеграция. Если
инструкция пригодилась, звезда поможет другим найти проект. Если хочешь
улучшить её, [начни с небольшого вклада](CONTRIBUTING.md).

## Возможности

- 121 навык в 20 предметных областях.
- Поиск по локальной библиотеке и опубликованному реестру.
- Валидация редакционной структуры и переносимый экспорт по спецификации Agent Skills.
- Генерация каталога, документации и npm-снимка.
- CI на Python 3.10–3.13, CodeQL и проверка сгенерированных файлов.

## Установка SDK и CLI

```bash
python -m pip install .  # из проверенного checkout в активном venv

agent-skills stats
agent-skills search fastapi
agent-skills search fastapi --remote
agent-skills validate
agent-skills quality
agent-skills catalog
```

Если реестр недоступен или вернул повреждённые данные, повторите поиск без `--remote`, чтобы искать в локальной библиотеке.

**Пакеты в реестрах:** в опубликованном [PyPI 4.1.1](https://pypi.org/project/agent-skills-library/4.1.1/) нет встроенных навыков, поэтому локальный поиск и установка требуют отдельной копии репозитория. Имя
`agent-skills-library` в npm занято другим пакетом. Для npm CLI используй команду
`node ./npm/bin/agent-skills.js list` из проверенной копии, а не установку по имени из реестра.

Версия 4.1.2 подготовлена в исходном коде как замена неполной сборке 4.1.1.
Локальный wheel или зелёный CI сами по себе не подтверждают публикацию.
До успешной проверки точной публичной версии используйте проверенную ревизию Git:
[порядок выпуска](https://github.com/ssrjkk/agent-skills/blob/main/docs/PACKAGE-RELEASE.md). Архив npm остаётся приватным;
новое имя в реестре не заявлено.

## Установка навыков

Эта ревизия содержит рабочий урок pytest и переносимый экспорт. Клонируйте в
обычную рабочую папку, не в каталог агента. Перед установкой просмотрите код.

```bash
git clone --no-checkout https://github.com/ssrjkk/agent-skills.git &&
cd agent-skills &&
git checkout --detach e7e29f74eba0be7f59ae96a812218a912253a385
```

Из проверенной копии:

```bash
python3 -m venv .venv-agent-skills &&
.venv-agent-skills/bin/python -m pip install . &&
.venv-agent-skills/bin/agent-skills search pytest &&
.venv-agent-skills/bin/agent-skills export --name pytest --target portable-pytest-ru --language ru
```

<details>
<summary>Windows: то же из PowerShell, без изменения PATH</summary>

Из каталога клонированного репозитория:

```powershell
git checkout --detach e7e29f74eba0be7f59ae96a812218a912253a385
if ($LASTEXITCODE -ne 0) { throw 'Не удалось открыть проверенный коммит' }
py -3 -m venv .venv-agent-skills
if ($LASTEXITCODE -ne 0) { throw 'Не удалось создать окружение SDK' }
.\.venv-agent-skills\Scripts\python.exe -m pip install .
if ($LASTEXITCODE -ne 0) { throw 'Не удалось установить SDK' }
.\.venv-agent-skills\Scripts\agent-skills.exe search pytest
.\.venv-agent-skills\Scripts\agent-skills.exe export --name pytest --target portable-pytest-ru --language ru
```

</details>

Откройте `portable-pytest-ru/pytest/SKILL.md`. Чтобы сделать основным
английский, задайте `--target portable-pytest-en --language en`. Без `--name`
экспортируется весь каталог. Целевая папка должна быть новой; команда
не меняет конфигурацию агента и не перезаписывает навыки.

После проверки можно перенести папку `pytest/` в каталог навыков проекта:
`.claude/skills/`, `.opencode/skills/`, `.cursor/skills/` или
`.windsurf/skills/`. Это пути проекта, не глобальные настройки.

Исходники в `.claude/skills/{domain}/{skill-name}/` содержат
дополнительные редакционные поля. `agent-skills install` по-прежнему копирует
эти исходники для совместимости. Для переноса используйте `export`, а не
ручное переименование `SKILL.ru.md`. CI проверяет оба варианта экспорта
[официальным валидатором](https://github.com/agentskills/agentskills/tree/83021e2be457a9b6679148719c1f6074f0ad975e/skills-ref).
Это проверка формата, а не гарантия поведения во всех моделях и клиентах.

## Локальные проверки

```bash
pip install -e ".[dev]"
make ci
```

`make ci` запускает lint, typecheck, тесты, валидацию навыков, roadmaps,
генерацию каталога и документации, проверку README и согласованность сайта.

## Документация

- [Каталог](https://ssrjkk.github.io/agent-skills/)
- [Учебная библиотека](https://ssrjkk.github.io/agent-skills/academy/library.ru.html) · [Журнал проверок](https://ssrjkk.github.io/agent-skills/academy/library.ru.html#verification)
- [Academy: практики QA, AI/ML и Web3](https://ssrjkk.github.io/agent-skills/academy/index.ru.html)
- [Реестр JSON](https://ssrjkk.github.io/agent-skills/skills_catalog.json)
- [IT Roadmaps](https://ssrjkk.github.io/agent-skills/roadmaps.html)
- [Руководства](https://ssrjkk.github.io/agent-skills/guides.html)
- [Архитектура](docs/ARCHITECTURE.md)
- [Безопасность](SECURITY.md)

## Лицензия

MIT — см. [LICENSE](LICENSE).

Автор и разработчик: [ssrjkk](https://github.com/ssrjkk).
