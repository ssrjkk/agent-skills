---
name: claude-code-commands
description: "Различайте shell-флаги, команды сессии Claude Code и явно вызываемый скилл без изменений."
category: engineering
tags: [claude-code-commands, engineering, russian]
models: [sonnet, opus]
version: 1.1
language: ru
original: claude-code-commands
author: ssrjkk
---

# Claude Code Commands

> Отделите локальную проверку CLI от работы с моделью.

## Быстрый старт
Возьмите установленный CLI или поставьте фиксированную версию в отдельный каталог. Для двух проверок вход не нужен.

```bash
mkdir claude-cli-lab
cd claude-cli-lab
npm install --save-exact @anthropic-ai/claude-code@2.1.346
./node_modules/.bin/claude --version
./node_modules/.bin/claude --help
```

## Когда использовать
- Когда нужно различить команды терминала и действия внутри сессии.
- Когда в проект нужен небольшой скилл, который человек вызывает явно.

## Лучшие практики
- `/init` создаёт `CLAUDE.md`, а не `AGENTS.md`. Проверьте содержимое. Ссылайтесь на реальные файлы через `@relative/path`, смотрите использование контекста в `/context`, сокращайте историю через `/compact`; для другой задачи используйте `/clear`.
- Изменения смотрите через `/diff` или Git, не через `/status`. Доступные команды подскажет `/help`.
- Хуки запускают команды, MCP даёт дополнительный доступ. Перед включением прочитайте конфигурацию и ограничьте разрешения.

## Зависимости
Версия для упражнения — CLI 2.1.346. Интерактивные и print-запросы к модели требуют собственную поддерживаемую учётную запись или настройку провайдера.

## Примеры
В проекте с разрешённой сессией сохраните `.claude/skills/docs-check/SKILL.md`. Запрет записи в шаблоне — инструкция, а не песочница. Используйте plan mode и настраивайте права отдельно.

`.claude/skills/docs-check/SKILL.md`

```markdown
---
name: docs-check
description: Review one documentation file for inaccurate setup instructions.
disable-model-invocation: true
---

Read the documentation file specified by $ARGUMENTS and cite any mismatch as
file:line, expected result, and evidence. Return "No verified mismatch" when
evidence is insufficient. Do not edit files or run the documented commands.
```

## По шагам
1. Проверьте CLI без входа.
2. В проекте, где у вас уже есть разрешённый доступ, начните сессию и откройте `/help`.
3. Запустите `/docs-check` для одного реального файла, сверьте строки и проверьте, что рабочее дерево не изменилось.

```text
/help
/docs-check README.md
/diff
```

## Проверка
Ожидайте номер установленной версии и строку Usage. Команды сессии сверены с документацией; локальная проверка не входит в аккаунт и не выполняет скилл с моделью.

## Решение проблем
Если команда не находится, проверьте, где вы её вводите: в shell или в сессии. Сверьте версию и `/help`, прежде чем копировать пример другого агента.

[CLI reference](https://code.claude.com/docs/en/cli-reference) · [Commands](https://code.claude.com/docs/en/commands) · [Skills](https://code.claude.com/docs/en/skills) · [Permissions](https://code.claude.com/docs/en/permissions)
