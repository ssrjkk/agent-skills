---
name: github-actions
description: "Design and statically validate least-privilege GitHub Actions workflows; replay harmless steps locally before remote CI."
category: devops
tags: [github-actions, devops, russian]
models: [sonnet, opus]
version: "1.1.0"
language: ru
updated: 2026-12-30
original: github-actions
author: ssrjkk
---
# GitHub Actions

## Когда использовать

Этот workflow показывает структуру задания без сторонних actions, checkout, секретов и деплоя. Проверкам PR не нужны продакшен-права.

## Быстрый старт

Сохраните как `.github/workflows/offline-fixture.yml`. Запустите локальный actionlint; многострочный shell-шаг можно повторить в одноразовой папке с Bash.

## Примеры

<!-- devops-contract-smoke -->
```yaml
name: Offline fixture
on:
  push:
  pull_request:
permissions: {}
jobs:
  smoke:
    runs-on: ubuntu-24.04
    timeout-minutes: 5
    steps:
      - name: Check line count
        shell: bash
        run: |
          printf '%s\n' alpha beta > sample.txt
          test "$(wc -l < sample.txt)" -eq 2
          printf 'fixture OK\n'
```

```bash
actionlint .github/workflows/offline-fixture.yml
```

## Пошаговая проверка

Выдавайте токену только нужные права; здесь они не нужны. Отделяйте привилегированный релиз от недоверенного входа из PR. Закрепляйте сторонние actions проверенным полным SHA и настройте обновления. Кэш нужен лишь для ускорения, артефакты сохраняйте осознанно.

Считайте заголовки PR, имена веток, тексты issue и содержимое артефактов недоверенными данными: передавайте их через переменные окружения и экранируйте в shell-командах, а не вставляйте выражения в скрипт. При ошибке команды завершайте job и проверяйте права отдельно для каждого задания, вместо выдачи write-токена всему репозиторию. Связывайте ключи кэша с lockfile и ОС; если результаты различаются, повторите сборку с чистым кэшем. Зелёный job подтверждает конкретный commit и проверенную матрицу, но не доказывает работу любого деплоя.

## Валидация

Успешный шаг печатает `fixture OK`. Выполняйте первую ошибку как завершение работы, чтобы финальная печать не скрывала сбой. В разрешённом репозитории отдельно проверьте фильтры событий, права токена и реальные логи runner.

## Ограничения

Местный lint и Bash не заменяют запуск GitHub Actions и не проверяют защиту ветки, секреты, квоты и выделение runner. В интерфейсе отличайте отсутствие триггера от очереди и сбоя задания.

## Источники

- [Workflow syntax](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax)
- [Secure use](https://docs.github.com/en/actions/reference/security/secure-use)
- [actionlint](https://github.com/rhysd/actionlint)
