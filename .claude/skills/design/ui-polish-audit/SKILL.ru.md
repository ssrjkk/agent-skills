---
name: ui-polish-audit
description: "Проверяйте визуальную иерархию, выравнивание, стабильность размеров, фокус и состояния на воспроизводимых примерах."
category: design
tags: [ui-polish, design, frontend, css, visual-hierarchy, alignment, ux]
models: [sonnet, opus, gpt-6, gemini-3, glm-5]
version: 1.1.0
created: 2026-10-28
updated: 2026-12-13
language: ru
original: ui-polish-audit
author: ssrjkk
---
# Аудит визуальной доводки UI

## Когда использовать

- Неровные карточки, скачущие цифры, нарушенная иерархия или невыразительный фокус.
- Если операция сломана, сначала чините сценарий, а потом пропорции.

## Зависимости

Современный браузер, без сборки и без внешних шрифтов.

## Быстрый старт

Сохраните HTML как `index.html`, а CSS как `demo.css` в той же папке. Откройте HTML в браузере.

```html
<!doctype html>
<html lang="ru">
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Аудит визуальной доводки UI</title>
<link rel="stylesheet" href="demo.css">
<main>
  <h1>Обзор задач</h1>
  <div class="card-grid">
    <article class="card"><h2>Активные задачи</h2><p class="metric">18</p><footer><a href="#active">Смотреть активные</a></footer></article>
    <article class="card"><h2>Закрытые задачи</h2><p>У этого блока текст длиннее: только задачи, для которых команда подтвердила результат.</p><footer><a href="#closed">Смотреть закрытые</a></footer></article>
  </div>
  <h2>Отчёт</h2><p id="active">Активные задачи: 18</p><p id="closed">Закрытые задачи: 24</p>
</main>
</html>
```

```css
*, *::before, *::after { box-sizing: border-box; }
body { margin: 0; font: 1rem/1.6 system-ui, sans-serif; color: #15201b; background: #fff; }
main { max-inline-size: 66rem; margin-inline: auto; padding: 1.25rem; }
h1 { font-size: clamp(1.75rem, 1.2rem + 2vw, 3rem); line-height: 1.15; }
:focus-visible { outline: 3px solid #1546a0; outline-offset: 3px; }

.card-grid { display: grid; gap: 1rem; grid-template-columns: repeat(auto-fit, minmax(min(100%, 19rem), 1fr)); }
.card { display: flex; flex-direction: column; padding: 1rem; border: 1px solid #657869; border-radius: .75rem; overflow-wrap: anywhere; }
.card h2 { margin-block-start: 0; text-wrap: balance; }
.card p { margin-block: 0 1rem; }
.card footer { margin-block-start: auto; }
.card a { display: inline-flex; align-items: center; min-block-size: 44px; padding-inline: .5rem; color: #1546a0; border: 1px solid transparent; }
.card a:hover { border-color: currentColor; }
.metric { font-variant-numeric: tabular-nums; }
```

## Примеры

```text
Экран: обзор задач, ширина 1280 CSS px.
До: кнопки в соседних карточках находятся на разных уровнях.
После: нижние края кнопок в одном ряду совпадают.
Повтор: 320 CSS px, длинные строки, Tab и Shift+Tab.
```

```css
.numeric-column { text-align: end; font-variant-numeric: tabular-nums; }
html { scrollbar-gutter: stable; }
```

## Пошагово

1. Снимите исходный материал: URL, ширину, язык, тему, состояние и шаги.
2. Разделите поведение и форму: проверьте фокус, порядок, переполнение и потерю информации до косметических правок.
3. Выравнивайте нижние края действий только внутри одного ряда. Не задавайте высоту текста ради выравнивания.
4. Резервируйте место под изображения и загружаемые блоки; проверяйте реальный переход между состояниями.
5. Подтвердите ожидаемые изменения DOM-измерением и визуально. Шрифты без табличных цифр не получат их от одного CSS-свойства.

## Проверка

- При 1280 CSS px нижние края действий в общем ряду совпадают. На 320 CSS px карточки складываются без горизонтальной прокрутки.
- Tab и Shift+Tab соблюдают последовательность. Рамка видна, а граница при наведении не меняет размер ссылки.
- `text-wrap: balance` не гарантирует отсутствие одиночного слова. Такое демо не измеряет CLS, контраст всех состояний или качество рендеринга шрифтов.

## Устранение неполадок

- Кнопка прыгает при наведении: резервируйте границу в исходном состоянии.
- Выравнивание сломалось после перевода: проверьте длинные строки и минимальный размер трека.
- Сдвиги при загрузке: запишите фактический переход и установите источник сдвига, а не только внешний симптом.

## Первоисточники

- [W3C/WAI: Focus Visible](https://www.w3.org/WAI/WCAG22/Understanding/focus-visible.html)
- [W3C/WAI: Reflow](https://www.w3.org/WAI/WCAG22/Understanding/reflow.html)
- [CSSWG: font-variant-numeric](https://drafts.csswg.org/css-fonts-4/#font-variant-numeric-prop)
- [Google: CLS](https://web.dev/articles/cls)
