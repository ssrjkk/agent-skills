---
name: gitlab-ci
description: "Write minimal GitLab jobs and distinguish runner execution, CI Lint, caches and artifacts."
category: devops
tags: [gitlab-ci, devops, russian]
models: [sonnet, opus]
version: "1.1.0"
language: ru
updated: 2026-12-30
original: gitlab-ci
---
# GitLab CI/CD

## Когда использовать

Перед созданием деплоя проверьте контракт runner на небольшом задании. Оно работает только с синтетическим текстом и не требует секретов или артефактов другого проекта.

## Быстрый старт

Сохраните как `.gitlab-ci.yml`. Поле image предполагает runner с контейнерным executor; shell executor работает на хосте runner. Скопируйте многострочный script в `smoke.sh` и запустите из временной папки в POSIX shell. Для разрешённого проекта отдельно используйте CI Lint.

## Примеры

<!-- devops-contract-smoke -->
```yaml
stages:
  - test

smoke:
  stage: test
  image: alpine:3.22
  timeout: 5 minutes
  script:
    - |
      printf '%s\n' alpha beta > sample.txt
      test "$(wc -l < sample.txt)" -eq 2 || exit 1
      printf 'fixture OK\n' > result.txt
  artifacts:
    paths:
      - result.txt
    expire_in: 1 day
```

```bash
sh -eu smoke.sh
cat result.txt
```

## Пошаговая проверка

Начните с одного этапа test. Кэшируйте переиспользуемые зависимости, а артефакты сохраняйте для людей или следующих задач. До добавления workflow rules определите правила для MR и веток. Ограничивайте доступ к учётным данным будущего деплоя.

Различайте артефакты и кэш: кэш может быть удалён или восстановлен из более раннего задания, а артефакт — явный результат успешно завершённой job. До архивации убедитесь, что нужный файл непустой; не скрывайте сбой теста последующей успешной командой. Для merge request перед заданием с учётными данными проверьте защиту переменных, теги runner и итоговую сборную конфигурацию CI. Не рассчитывайте получить защищённую переменную деплоя из незащищённой ветки.

## Валидация

Ожидайте файл из двух строк и `result.txt` с `fixture OK`. В разрешённом проекте проверьте загрузку и хранение артефакта настоящим runner. `expire_in` не гарантирует мгновенного удаления.

## Ограничения

Запуск sh не проверяет схему GitLab, объединённые include, загрузку образа, подбор runner или отправку артефактов. Если job ждёт, проверьте назначение runner, executor, теги и настройки защиты до правки скрипта.

## Источники

- [CI YAML reference](https://docs.gitlab.com/ci/yaml/)
- [CI Lint](https://docs.gitlab.com/ci/yaml/lint/)
- [Job artifacts](https://docs.gitlab.com/ci/jobs/job_artifacts/)
