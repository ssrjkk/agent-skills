---
name: diagram-as-code
description: "Пишите и локально рендерите небольшие диаграммы процессов и взаимодействий в Mermaid."
category: design
tags: [design, engineering, russian]
models: [sonnet, opus]
version: 1.1
language: ru
original: diagram-as-code
author: ssrjkk
---

# Diagram as Code

> Храните исходник диаграммы рядом с описываемым процессом.

## Быстрый старт
Создайте каталог и установите фиксированную версию Mermaid CLI. Нужен Chromium; если загрузка заблокирована, подключите установленный браузер по инструкции ниже.

```bash
mkdir mermaid-review-lab
cd mermaid-review-lab
npm init -y
npm install --save-dev --save-exact @mermaid-js/mermaid-cli@12.2.0
```

## Когда использовать
- Для сообщений между участниками используйте sequence diagram, для жизненного цикла одного объекта — state diagram.
- Границы системы лучше показать отдельной схемой C4 Context/Container, не смешивая уровни в одном процессе.

## Лучшие практики
- Называйте участников как в продукте и подписывайте решения. Рендерер проверяет синтаксис, а не соответствие реальной системе.
- Добавляйте доступные заголовки и описания, а рядом краткий текст: не все площадки сохраняют метаданные SVG или дают увеличить схему.
- Обрабатывайте исходники как код: доверенные файлы рендерите со штатными настройками безопасности, не добавляйте непроверенные удалённые включения.

## Зависимости
Рекомендуется Node.js 24. В примере Mermaid CLI 12.2.0 и Chromium.

## Примеры
Сохраните тела блоков как `review.mmd` и `request.mmd`. Это разные представления одного вымышленного процесса ревью.

`review.mmd`

```mermaid
stateDiagram-v2
    accTitle: Review lifecycle
    accDescr: A draft enters review. Requested changes reopen the draft; approval ends the review.
    [*] --> Draft
    Draft --> InReview: submit
    InReview --> Draft: request changes
    InReview --> Approved: approve
    Approved --> [*]
```

`request.mmd`

```mermaid
sequenceDiagram
    accTitle: Submitting a draft
    accDescr: The author submits a draft; the service queues complete drafts and asks for edits otherwise.
    participant Author
    participant Review as Review service
    Author->>Review: Submit draft
    alt Required fields present
        Review-->>Author: Queued
    else Required fields missing
        Review-->>Author: Correct draft
    end
```

## По шагам
1. Напишите один вопрос к каждому представлению.
2. Сохраните исходники и отрендерите оба варианта.
3. Осмотрите SVG и добавьте рядом текстовое описание.

```bash
npx mmdc -i review.mmd -o review.svg -b white
npx mmdc -i request.mmd -o request.svg -b white
```

## Проверка
Ожидайте корректные SVG с доступными заголовками и описаниями. Проверьте обе ветки ответа и возврат на доработку. Перед публикацией проверьте контраст и читаемость на целевой площадке в светлой и тёмной темах.

## Решение проблем
Версия Mermaid на площадке может отставать от локального CLI. Проверьте схему там или публикуйте SVG с текстовым описанием. Настройку Chromium см. в руководстве CLI.

[Mermaid CLI](https://github.com/mermaid-js/mermaid-cli) · [Existing browser](https://github.com/mermaid-js/mermaid-cli/blob/master/docs/already-installed-chromium.md) · [State syntax](https://mermaid.js.org/syntax/stateDiagram.html) · [Sequence syntax](https://mermaid.js.org/syntax/sequenceDiagram.html) · [C4 model](https://c4model.com/)
