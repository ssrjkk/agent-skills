---
name: modern-css
description: "Use modern CSS: layout (grid/flex), custom properties, container queries, cascade layers, and responsive design. Use for maintainable styling."
category: frontend
tags: [modern-css, frontend, russian]
models: [sonnet, opus]
version: "1.0"
language: ru
original: modern-css
author: ssrjkk
---
# Современный CSS

> Адаптируйте компонент к месту на странице, сохраняя рабочий базовый вариант без новых возможностей CSS.

## Когда использовать
- Один компонент показывается в боковой панели, основной колонке или встроенном блоке.
- Дизайн-системе нужны предсказуемые переопределения и поддержка разных направлений письма.
- Для изменений всей страницы и настроек пользователя (например, уменьшенного движения) лучше медиазапрос. Не выводите из ширины окна доступную ширину компонента.

## Зависимости

Фреймворк и сборка не нужны. Для демо нужен современный браузер. В проекте сначала определите список поддерживаемых версий и сделайте базовую раскладку в одну колонку.

## Быстрый старт

Сохраните как `index.html`:

```html
<!doctype html>
<html lang="ru">
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Адаптивные карточки</title>
<link rel="stylesheet" href="cards.css">
<main class="demo">
  <section class="slot narrow" aria-label="Узкая область">
    <article class="card">
      <h2>Начало работы</h2>
      <div><p>Начните с руководства.</p><a href="#guide">Читать руководство</a></div>
    </article>
  </section>
  <section class="slot" aria-label="Широкая область">
    <article class="card">
      <h2>Начало работы</h2>
      <div><p>Начните с руководства.</p><a href="#guide">Читать руководство</a></div>
    </article>
  </section>
  <h2 id="guide">Руководство</h2>
</main>
</html>
```

Рядом сохраните `cards.css`, затем откройте `index.html`:

```css
@layer base, components;
@layer base {
  :root { color-scheme: light dark; }
  body { font: 1rem/1.5 system-ui, sans-serif; }
  :focus-visible { outline: 2px solid currentColor; outline-offset: 3px; }
}
@layer components {
  .demo { display: grid; gap: 1rem; max-inline-size: 60rem; margin-inline: auto; }
  .slot { container: card-slot / inline-size; }
  .narrow { max-inline-size: 18rem; }
  .card {
    display: grid;
    grid-template-columns: minmax(0, 1fr);
    gap: 1rem;
    overflow-wrap: anywhere;
    padding: 1rem;
    border: 1px solid GrayText;
    border-color: color-mix(in srgb, CanvasText 50%, Canvas);
  }
  @container card-slot (inline-size >= 32rem) {
    .card { grid-template-columns: minmax(0, 1fr) minmax(0, 2fr); }
  }
}
```

Обе карточки находятся в одном окне. При большой ширине только вторая раскладывается в две колонки; ниже порога обе остаются в одной. Запрос измеряет именованную обёртку и применяет стили к **потомку**, не к самой обёртке. Ограничение `inline-size` может изменить размер обёртки, если та зависит от содержимого; задайте ей доступную ширину через родительский трек или растягивание.

## Примеры

Внутренний минимум не даёт колонке шириной 15rem выйти за границы более узкой области:

```css
.catalog {
  display: grid;
  gap: 1rem;
  grid-template-columns: repeat(auto-fit, minmax(min(100%, 15rem), 1fr));
}
```

Чтобы строки использовали колонки родительской сетки, растяните каждую на обе колонки и включите subgrid. Без поддержки останутся независимые сетки с двумя колонками:

```css
.aligned-list {
  display: grid;
  grid-template-columns: minmax(0, 1fr) minmax(0, 2fr);
  gap: 1rem;
}
.aligned-row {
  display: grid;
  grid-column: 1 / -1;
  grid-template-columns: minmax(0, 1fr) minmax(0, 2fr);
  gap: inherit;
}
@supports (grid-template-columns: subgrid) {
  .aligned-row { grid-template-columns: subgrid; }
}
```

## Пошагово
1. Сделайте узкий базовый вариант. Берите Grid для выравнивания по трекам, Flexbox для одной оси.
2. Задайте токены через пользовательские свойства, используйте логические размеры и отступы, проверьте перенос текста.
3. Объявите порядок слоёв один раз. Для **обычных** деклараций поздние слои побеждают ранние, стили без слоя побеждают все слои. Для важных деклараций порядок обратный.
4. Добавьте именованный контейнерный запрос. Оставьте базовые свойства вне условия; запасное значение объявите перед новым.
5. Проверьте узкую и широкую область в одном окне. Перед релизом проверьте фокус с клавиатуры, тёмную тему, масштаб, длинные переводы и RTL.

## Проверка
- При ширине окна 1100px первая карточка занимает одну колонку, вторая две. При 320px обе в одну колонку, горизонтальной прокрутки нет.
- Tab переводит фокус на первую ссылку с видимой рамкой. Проверка рамки не заменяет аудит доступности.
- Автопроверка примера покрывает только Chromium. Дополнительно проверьте нужные версии WebKit и Firefox; успешный запуск не измеряет производительность.

## Устранение неполадок
- **Запрос не срабатывает:** проверьте, что целевой элемент вложен в подходящий именованный контейнер, и измерьте ширину контейнера.
- **Сетка выходит за границы:** проверьте минимальные размеры треков и длинные строки. Используйте `minmax(0, 1fr)` только там, где трек должен сжиматься, и задайте правила переноса.
- **Переопределение проигрывает:** проверьте источник правила, важность и слой, прежде чем увеличивать специфичность.

## Первоисточники
- [CSSWG: контейнерные запросы размеров](https://drafts.csswg.org/css-conditional-5/#size-container)
- [W3C: порядок слоёв каскада](https://www.w3.org/TR/css-cascade-5/#layer-order)
- [W3C Grid Level 2: subgrid](https://www.w3.org/TR/css-grid-2/#subgrids)
