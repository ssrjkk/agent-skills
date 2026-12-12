# Agent Skills

[«На полях»: SDK и CLI](docs/margins/README.ru.md) · [Four-arm benchmark / Бенчмарк](docs/MARGINS-BENCHMARK.md)

> **Языки:** [English](README.md) · [Русский](README.ru.md)

Актуальные [модели и условия совместимости](.claude/MODELS.md).

Библиотека из 121 двуязычного навыков в формате Agent Skills: английский `SKILL.md`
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
| Примерить навык, не меняя настройки агента | После установки SDK из этой копии: `agent-skills search pytest`, затем `agent-skills install pytest --target .demo-skills`. Просмотри файлы, прежде чем переносить их в каталог агента. |

Навык — это инструкция, а не отдельная модель или готовая интеграция. Если
инструкция пригодилась, звезда поможет другим найти проект. Если хочешь
улучшить её, [начни с небольшого вклада](CONTRIBUTING.md).

## Возможности

- 121 навык в 20 предметных областях.
- Поиск по локальной библиотеке и опубликованному реестру.
- Валидация frontmatter, качества и совместимости с агентами.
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

<details>
<summary>Windows: проверить SDK без изменения PATH</summary>

В PowerShell из корня репозитория:

```powershell
py -3 -m venv .venv-demo
.\.venv-demo\Scripts\python.exe -m pip install .
.\.venv-demo\Scripts\agent-skills.exe search pytest
.\.venv-demo\Scripts\agent-skills.exe install pytest --target .demo-skills
```

</details>

**Пакеты в реестрах:** в опубликованном [PyPI 4.1.1](https://pypi.org/project/agent-skills-library/4.1.1/) нет встроенных навыков, поэтому локальный поиск и установка требуют отдельной копии репозитория. Имя
`agent-skills-library` в npm занято другим пакетом. Для npm CLI используй команду
`node ./npm/bin/agent-skills.js list` из проверенной копии, а не установку по имени из реестра.

## Установка навыков

```bash
git clone https://github.com/ssrjkk/agent-skills.git
cd agent-skills
bash scripts/install.sh e1edfe0478a7377fa4f4a107ade2057b0d8f8e25 .venv-agent-skills
.venv-agent-skills/bin/agent-skills search pytest
.venv-agent-skills/bin/agent-skills install pytest --target .demo-skills
```

Открой `.demo-skills/qa/pytest/SKILL.md` или `SKILL.ru.md`, чтобы увидеть, что прочитает агент.
Команды не затрагивают настройки агента и уже установленные навыки. Скрипт проверяет Git-коммит,
создаёт новое окружение Python и не подменяет установку пакетом из реестра.

Каждый навык — отдельная директория:

```text
.claude/skills/
  {domain}/
    {skill-name}/
      SKILL.md
      SKILL.ru.md
```

Тот же формат используется в `.opencode/skills/`, `.cursor/skills/` и других
каталогах агентов, реализующих Agent Skills.

## Локальные проверки

```bash
pip install -e ".[dev]"
make ci
```

`make ci` запускает lint, typecheck, тесты, валидацию навыков, roadmaps,
генерацию каталога и документации, проверку README и согласованность сайта.

## Документация

- [Каталог](https://ssrjkk.github.io/agent-skills/)
- [Academy: практики QA, AI/ML и Web3](https://ssrjkk.github.io/agent-skills/academy/index.ru.html)
- [Реестр JSON](https://ssrjkk.github.io/agent-skills/skills_catalog.json)
- [IT Roadmaps](https://ssrjkk.github.io/agent-skills/roadmaps.html)
- [Руководства](https://ssrjkk.github.io/agent-skills/guides.html)
- [Архитектура](docs/ARCHITECTURE.md)
- [Безопасность](SECURITY.md)

## Лицензия

MIT — см. [LICENSE](LICENSE).

Автор и разработчик: [ssrjkk](https://github.com/ssrjkk).
