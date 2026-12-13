---
name: git-workflow
description: "Use Git effectively: branching, commits, rebase vs merge, history hygiene, conflict resolution, and collaboration workflows. Use for any git-based project."
category: engineering
tags: [git-workflow, engineering, russian]
models: [sonnet, opus]
version: "1.1.0"
language: ru
original: git-workflow
author: ssrjkk
---
# Рабочий процесс Git

Различайте рабочую копию, локальную историю и общую историю. Способ восстановления зависит от того, опубликованы ли коммиты.

## Быстрый старт

Понадобятся Git 2.28+ и Bash. Запускайте пример только в новой одноразовой папке вне любых репозиториев. Удалённых репозиториев и сетевых вызовов нет.

## Когда использовать

- Перед изменениями проверяйте статус и индекс. Не считайте чужие файлы или ветки одноразовыми.
- Для общих коммитов предпочтительнее отмена или согласованный исправляющий коммит. Перед rebase неопубликованной работы проверьте правила репозитория.

## Порядок работы

1. Выполните `git status --short --branch` и просмотрите изменения. Не удаляйте и не сбрасывайте посторонние правки.
2. Начинайте с нужной базовой ветки, индексируйте конкретные файлы, проверяйте `git diff --cached`.
3. Перед публикацией протестируйте итоговое состояние. Выбор merge-коммита, squash или rebase определяется правилами проекта: это разные истории.
4. Сохраняйте опубликованную историю. После проверки выбранного коммита используйте `git revert`; для отмены merge-коммита нужно отдельно определить основного родителя.

## Примеры

Создайте локальную историю и отмените уже добавленное изменение без перезаписи старых коммитов:

```bash
git init --initial-branch=main .
git config user.name "Local Git Skill"
git config user.email "lab@example.test"
printf 'baseline
' > example.txt
git add -- example.txt
git commit -m "Add baseline"

git switch -c feat/edit
printf 'changed
' > example.txt
git add -- example.txt
git commit -m "Change example"

git switch main
git merge --ff-only feat/edit
git revert --no-edit HEAD
```

Проверьте репозиторий, не выходя из временной папки:

```bash
git merge-base --is-ancestor feat/edit main
git show main:example.txt
git status --porcelain
```

## Проверка

- Верхний коммит ветки остаётся предком исправленного `main`, файл восстановлен, рабочая копия чистая.
- Состояние файла и история проверяются отдельно. Отмена убирает изменение из актуальной версии, но оставляет исходный коммит. При утечке секрета отзовите его и действуйте по правилам реагирования проекта.

## Диагностика

- Конфликт rebase: изучите файлы, внесите решение, индексируйте только проверенные исправления и выполните `git rebase --continue`. При сомнении `git rebase --abort` завершит незаконченный rebase отменой.
- Потерянный коммит: найдите его через `git reflog` и создайте ветку восстановления. Не запускайте `reset --hard` вслепую.
- Non-fast-forward: сначала загрузите и сравните истории, затем согласуйте или выполните интеграцию. Принудительная отправка может удалить чужую работу и не является стандартным ответом.

## Источники

- [git-init](https://git-scm.com/docs/git-init)
- [git-merge-base](https://git-scm.com/docs/git-merge-base)
- [git-revert](https://git-scm.com/docs/git-revert)
- [git-rebase](https://git-scm.com/docs/git-rebase)
