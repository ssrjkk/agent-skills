---
name: jenkins
description: "Use Declarative Jenkins stages with bounded jobs and intentionally archived artifacts."
category: devops
tags: [jenkins, devops, russian]
models: [sonnet, opus]
version: "1.1.0"
language: ru
updated: 2026-12-30
original: jenkins
author: ssrjkk
---
# Jenkins Pipeline

## Когда использовать

Версионируйте Jenkinsfile, если команда уже обслуживает Jenkins и его агенты. Примеру нужен Unix-агент с shell; он не скачивает код приложения и не использует секреты.

## Быстрый старт

Сохраните как `Jenkinsfile`. Для валидации нужен разрешённый контроллер с плагинами Declarative Pipeline. Для локального повтора скопируйте shell-блок в `smoke.sh` во временной папке и замените двойные обратные слеши одиночными, как в этой строке Groovy.

## Примеры

<!-- devops-contract-smoke -->
```groovy
pipeline {
    agent any

    options {
        skipDefaultCheckout()
        timeout(time: 5, unit: 'MINUTES')
    }

    stages {
        stage('Smoke') {
            steps {
                sh '''
                  printf '%s\\n' alpha beta > sample.txt
                  test "$(wc -l < sample.txt)" -eq 2 || exit 1
                  printf 'fixture OK\\n' > result.txt
                '''
                archiveArtifacts artifacts: 'result.txt'
            }
        }
    }
}
```

```bash
sh -eu smoke.sh
cat result.txt
```

## Пошаговая проверка

Отделите контроллер от выполнения сборок и выбирайте подходящий label агента в общей среде. Ограничивайте время, набор плагинов и доступ недоверенных сборок. Архивируйте только нужный вывод, не храните секреты в Jenkinsfile и не печатайте их.

Для недоверенного кода сборки выбирайте одноразовый агент с подходящим label, а не общий контроллер или долгоживущий агент. Считайте архивированные файлы и логи потенциально чувствительными: выбирайте только нужные пути, задавайте срок хранения и не публикуйте архив всего workspace. Отличайте воспроизводимые ошибки кода или тестов от временных ошибок выделения агента; не добавляйте безусловные повторы этапов с побочными эффектами. Отделяйте тестовый файл от учётных данных и проверяйте содержимое архива, а не только успешный статус stage.

## Валидация

Shell-часть должна создать `result.txt` с `fixture OK`. Запустите официальный Declarative linter, затем проверьте этап и артефакт на разрешённой временной установке.

## Ограничения

Успех локального shell не означает проверку грамматики Declarative, CPS, плагинов, очереди, агента и архивации. Настройка контроллера и деплой не входят в пример. При остановке отличайте очередь, выделение агента и выполнение шага.

## Источники

- [Pipeline syntax](https://www.jenkins.io/doc/book/pipeline/syntax/)
- [Declarative linter](https://www.jenkins.io/doc/book/pipeline/development/#linter)
- [Archive artifacts](https://www.jenkins.io/doc/pipeline/steps/core/#archiveartifacts-archive-the-artifacts)
