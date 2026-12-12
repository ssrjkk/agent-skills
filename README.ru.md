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

**Пакеты в реестрах:** опубликованный PyPI 4.1.1 не включает каталог и «На полях». Имя
`agent-skills-library` в npm занято другим пакетом. Для npm CLI используй команду
`node ./npm/bin/agent-skills.js list` из проверенной копии, а не установку по имени из реестра.

## Установка навыков

```bash
git clone https://github.com/ssrjkk/agent-skills.git
cd agent-skills
bash scripts/install.sh 98cb98da55523ff5ced420effd9ef4829406f7eb .venv-agent-skills
.venv-agent-skills/bin/agent-skills install margins --target ~/.claude/skills
```

Пример фиксирует проверенный коммит. Скрипт не меняет уже установленный SDK и не пишет в глобальный Python. Для Windows: создать и активировать venv, затем установить проверенную копию репозитория через `python -m pip install .`.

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
