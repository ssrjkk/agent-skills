---
name: tailwind-v4
description: "Style with Tailwind CSS v4: smaller config, container queries, 3D transforms, and the v3 upgrade path. Use for utility-first responsive UIs."
category: frontend
tags: [tailwind-v4, frontend, russian]
models: [sonnet, opus]
version: "1.0"
language: ru
original: tailwind-v4
---
# Tailwind CSS v4

> Объявляйте токены в CSS, собирайте адаптивные утилиты и проверяйте результат в браузере.

## Когда использовать
- Для новых интерфейсов на утилитах или постепенного перехода с v3 при подходящей матрице браузеров.
- Для общей дизайн-системы с генерируемыми при сборке классами и пользовательскими свойствами CSS.
- Если проект обязан работать в браузерах старше пороговых для v4, оставайтесь на v3.4. Переход не сводится к замене импорта.

## Зависимости

В изолированном демо зафиксированы Tailwind CSS и CLI версии 4.3.5, проверено с Node 24. Руководство по переходу указывает Safari 16.4+, Chrome 111+ и Firefox 128+ как базовые требования v4. Проверяйте используемые возможности в браузерах вашего проекта.

## Быстрый старт

В новой пустой папке:

```bash
npm init -y
npm install --save-dev --save-exact tailwindcss@4.3.5 @tailwindcss/cli@4.3.5
```

Сохраните как `input.css`:

```css
@import "tailwindcss" source(none);
@source "./index.html";

@theme {
  --color-brand: #3730a3;
}
```

Сохраните как `index.html`:

```html
<!doctype html>
<html lang="ru">
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Адаптивные инструменты</title>
<link rel="stylesheet" href="output.css">
<main class="mx-auto max-w-4xl space-y-6 px-4 py-8">
  <section class="@container/cards max-w-xs" aria-label="Узкая область">
    <div class="grid grid-cols-1 gap-3 @md/cards:grid-cols-2">
      <a href="#guide" class="rounded bg-brand px-4 py-2 text-white focus-visible:outline-2 focus-visible:outline-offset-4">Читать руководство</a>
      <p class="text-balance inset-shadow-sm p-2">Проверьте источники и испытайте результат.</p>
    </div>
  </section>
  <section class="@container/cards" aria-label="Широкая область">
    <div class="grid grid-cols-1 gap-3 @md/cards:grid-cols-2">
      <a href="#guide" class="rounded bg-brand px-4 py-2 text-white focus-visible:outline-2 focus-visible:outline-offset-4">Читать руководство</a>
      <p class="text-balance inset-shadow-sm p-2">Проверьте источники и испытайте результат.</p>
    </div>
  </section>
  <h2 id="guide" class="font-semibold">Руководство</h2>
</main>
</html>
```

Соберите CSS перед открытием HTML:

```bash
npx @tailwindcss/cli -i input.css -o output.css --minify
```

Из токена цвета верхнеуровневого `@theme` получается класс `bg-brand`. `@container/cards` обозначает обёртки, а `@md/cards:grid-cols-2` срабатывает при ширине именованного контейнера от 28rem по умолчанию. В отличие от варианта окна `md:`, условие может сработать для широкой обёртки, но не для узкой в том же окне.

## Примеры

Сканер ищет полные имена классов. Храните конечный список в подключённом шаблоне или JS-файле (например, добавьте в демо `@source "./status.js";`, если используете этот фрагмент в `status.js`):

```js
const statusClass = {
  ready: "bg-emerald-700 text-white",
  paused: "bg-amber-200 text-amber-950",
};
element.className = statusClass[status] ?? "bg-slate-100 text-slate-950";
```

Не собирайте класс из фрагментов вроде `bg-${color}-700`. Если значения невозможно перечислить, передавайте проверенное значение через пользовательское свойство CSS и применяйте к нему статический класс.

## Пошагово
1. Выберите одну интеграцию: CLI для статики, официальный плагин для Vite или отдельный пакет PostCSS для существующей сборки. Сохраняйте lockfile в проекте.
2. Импортируйте Tailwind и объявите токены через верхнеуровневый `@theme`. Для переменных, не создающих утилиты, используйте обычные CSS-свойства с префиксом `--`.
3. Используйте автоматическое обнаружение классов или явно задайте `@source` для игнорируемых файлов и общих пакетов. В примере автоматическое сканирование отключено, чтобы список источников был виден.
4. При миграции проверьте браузеры, изменения Preflight, переименованные размеры вроде `shadow-sm`, параметры границ и колец. Старый JS-конфиг можно подключить через `@config`, но v4 не ищет его автоматически. Утилите миграции нужен Node 20+.
5. Соберите CSS для релиза и проверьте итоговые стили и навигацию с клавиатуры. Сравнивайте размеры и скорость только для эквивалентных страниц и настроек.

## Проверка
- В минимизированном CSS есть `bg-brand`, `inset-shadow-sm` и правило для именованного контейнера. Посторонний класс из неподключённого файла в сборку не попадает.
- В Chromium при ширине окна 1100px первая сетка имеет одну колонку, вторая две; при 320px обе имеют одну, горизонтальной прокрутки нет. Фон ссылки равен `rgb(55, 48, 163)`.
- Проверьте рамку фокуса на первой ссылке при нажатии Tab. Демо не покрывает Vite/PostCSS, реальную миграцию v3, сравнение размеров или совместимость с другими браузерами.

## Устранение неполадок
- **Стилей нет:** убедитесь, что отдельный пакет CLI установлен, сборка завершилась и HTML загружает `output.css`, а не входной файл.
- **Пропали отдельные классы:** проверьте полные имена и расположение источников относительно CSS. Для небольшого известного набора используйте `@source inline("…")`.
- **Не работает адаптив:** различайте пороги ширины окна и контейнера. Имя и тип задайте обёртке, вариант примените к потомку.

## Первоисточники
- [Tailwind CLI](https://tailwindcss.com/docs/installation/tailwind-cli)
- [Токены темы](https://tailwindcss.com/docs/theme) · [Контейнерные запросы](https://tailwindcss.com/docs/responsive-design#container-queries)
- [Обнаружение классов](https://tailwindcss.com/docs/detecting-classes-in-source-files)
- [Миграция на v4](https://tailwindcss.com/docs/upgrade-guide) · [Релиз 4.3.5](https://github.com/tailwindlabs/tailwindcss/releases/tag/v4.3.5)
