---
name: design-taste-direction
description: "Стройте визуальный характер вокруг полезного действия; проверяйте адаптивность, контраст и клавиатуру на рабочем примере."
category: design
tags: [art-direction, design, typography, color-palette, branding, ui, frontend]
models: [sonnet, opus, gpt-6, gemini-3, glm-5]
version: 1.1
created: 2026-10-28
updated: 2026-12-13
language: ru
original: design-taste-direction
author: ssrjkk
---

# Intentional Art Direction

> Field Ledger: спокойный каталог образцов, а не дашборд под видом лендинга.

## Быстрый старт
Сначала опишите читателя и важный объект. Здесь это полевые исследователи, бумажная этикетка и запись, которую можно открыть.

## Когда использовать
- Когда скриншоты выглядят одинаково, а основное действие непонятно.
- Когда палитру, шрифты и декор нужно связать одной идеей.

## Лучшие практики
- Берите цвета из предметной области, а не из универсальной пропорции или списка запрещённых оттенков. Проверяйте реальные пары текста и фона.
- Оставляйте один выразительный объект. Сначала выстройте иерархию типографикой и расстояниями.
- Проверяйте реальные строки, запасные шрифты и покрытие алфавита. Preconnect не гарантирует отсутствие подмены шрифта или сдвига макета.

## Зависимости
Актуальный браузер. В примере нет внешних шрифтов, JS, стоковых фото или сетевых запросов.

## Примеры
Сохраните пример как `field-ledger.html` и откройте в браузере. Нативный раскрывающийся блок — главное действие.

`field-ledger.html`

```html
<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Field Ledger</title>
  <style>
    * { box-sizing: border-box; }
    :root { color: #17261f; background: #f5efdb; font: 100%/1.5 system-ui, sans-serif; }
    body { margin: 0; }
    main { max-inline-size: 62rem; margin-inline: auto; padding: clamp(1rem, 5vw, 3rem); }
    .issue, .ref { font-family: ui-monospace, monospace; }
    .issue { overflow-wrap: anywhere; border-block-end: 1px solid #807758; padding-block-end: .5rem; }
    h1 { font: 700 clamp(2.6rem, 8vw, 6.8rem)/1 Georgia, serif; margin: 1rem 0; }
    .intro { max-inline-size: 34ch; }
    details { margin-block-start: 1rem; background: #fff9e9; border: 1px solid #807758;
      border-inline-start: .4rem solid #35664f; min-inline-size: 0; }
    summary { min-block-size: 44px; padding: .75rem 1rem; color: #204734; font-weight: 700; cursor: pointer; }
    summary:focus-visible { outline: 3px solid #204734; outline-offset: 2px; }
    .record { margin: 0; padding: .75rem 1rem 1rem; overflow-wrap: anywhere; }
    @media (min-width: 48rem) {
      .spread { display: grid; grid-template-columns: 1fr 1fr; align-items: start; gap: 2rem; }
    }
  </style>
</head>
<body>
  <main>
    <p class="issue">FIELD NOTES / ISSUE 04</p>
    <h1>Field Ledger</h1>
    <div class="spread">
      <div>
        <p class="intro">Specimens collected where the river bends around the quarry.</p>
        <p lang="ru">Полевой журнал: образцы у старого карьера.</p>
      </div>
      <details>
        <summary>Open specimen 04</summary>
        <p class="record"><span class="ref">QL–04</span> · River clay, thin ochre layer. North bank transect.</p>
      </details>
    </div>
  </main>
</body>
</html>
```

## По шагам
1. Постройте первый экран вокруг объекта вашего продукта.
2. Проверьте его при 320 CSS px с реальным текстом и клавиатурой.
3. Сравните другой вариант с целевой аудиторией: узнайте, что стало легче найти, а не ставьте балл за вкус.

## Проверка
Размер управляющего элемента не менее 44 px. Tab переводит на него фокус, Enter раскрывает карточку, пробел закрывает её при сохранённом фокусе. При 320 и 1024 CSS px нет горизонтального переполнения. Контраст текста и видимость рамки фокуса проверяйте отдельно. Вкус и удобство оценивают люди, не автоматическая проверка.

## Решение проблем
Если действие теряется, сначала поднимите запись выше, а не усиливайте цвет. Длинную локализацию переносите, а не обрезайте.

[WCAG 2.2](https://www.w3.org/TR/WCAG22/) · [HTML details](https://html.spec.whatwg.org/multipage/interactive-elements.html#the-details-element) · [Resource hints](https://html.spec.whatwg.org/multipage/links.html#link-type-preconnect)
