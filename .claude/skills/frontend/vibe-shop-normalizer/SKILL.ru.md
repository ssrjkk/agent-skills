---
name: vibe-shop-normalizer
description: "Cleans up storefront markup and measures layout regressions with responsive, accessible product cards; avoids blanket zero-CLS guarantees."
category: frontend
tags: [frontend, ecommerce, css, responsive, performance, testing, tailwind]
models: [sonnet, opus, gpt-6, gemini-3, glm-5]
version: 1.0.0
created: 2026-10-28
updated: 2026-10-28
language: ru
original: vibe-shop-normalizer
author: ssrjkk
---
# Storefront Layout & DOM Cleanup

## Когда использовать

Используйте, когда после ряда правок конфликтуют стили, сломались DOM-контракты или карточки сдвигаются при загрузке картинок. Сохраните рабочие маршруты, привязки данных и оформление заказа. Смена темы — выбор дизайна, а не исправление сдвигов.

## Быстрый старт

В этом примере npm не нужен. Сохраните HTML как `index.html`, создайте рядом тестовое изображение и запустите сервер только для временной папки на loopback.

```bash
cat > product.svg <<'SVG'
<svg xmlns="http://www.w3.org/2000/svg" width="240" height="240" viewBox="0 0 240 240">
  <rect x="100" y="20" width="40" height="200" rx="18" fill="#426b95"/>
  <circle cx="120" cy="120" r="48" fill="#173353"/>
</svg>
SVG
```

## Примеры

<!-- catalog-quality-smoke -->
```html
<!doctype html>
<html lang="en">
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Stable catalog cards</title>
<style>
  * { box-sizing: border-box; }
  html { scrollbar-gutter: stable; }
  body { margin: 0; padding: 1rem; font: 1rem/1.5 system-ui; }
  .cards { display: grid; grid-template-columns: repeat(auto-fit, minmax(min(100%, 14rem), 1fr)); gap: 1rem; }
  article { min-inline-size: 0; border: 1px solid; padding: 1rem; }
  .photo { aspect-ratio: 1; background: #f4f5f7; }
  .photo img { display: block; width: 100%; height: 100%; object-fit: contain; }
  h2 { overflow-wrap: anywhere; }
  .price,.count { font-variant-numeric: tabular-nums; }
  .count { display: inline-block; min-inline-size: 3ch; }
</style>
<main>
  <h1>Catalog</h1>
  <p role="status">In cart: <span class="count" id="count">9</span></p>
  <div class="cards">
    <article>
      <div class="photo">
        <img src="product.svg" width="240" height="240" alt="Blue prototype watch">
      </div>
      <h2>Prototype watch</h2>
      <p class="price">$19.00</p>
      <button id="add" type="button">Add watch</button>
    </article>
    <article><h2>Replacement strap</h2><p class="price">$5.00</p></article>
  </div>
</main>
<script>
  const count = document.querySelector('#count');
  document.querySelector('#add').addEventListener('click', () => {
    count.textContent = String(Number(count.textContent) + 1);
  });
</script>
</html>
```

```bash
python -m http.server 8000 --bind 127.0.0.1
```

## Пошаговая проверка

1. Запишите проблемный брейкпоинт, действие и видимый результат до правок. Сохраните контракты маршрутов, подписей и оформления заказа.
2. Проверьте уникальность ID. Для дублей и утёкших шаблонов используйте парсер или DOM, а не поиск по строке атрибутов. Найдите причину переполнения вместо глобального скрытия.
3. Укажите реальные размеры изображения и зарезервируйте место. Разрешите длинным заголовкам переноситься, зарезервируйте место для ожидаемых разрядов счётчика и не убирайте индикатор фокуса. Тема и пропорции карточки зависят от проекта.
4. Оставьте один редактируемый шаблон; копии генерируйте при сборке. Останавливайте таймеры при завершении работы: `unref()` из Node.js не очищает браузерный таймер.

## Валидация

Задержите загрузку картинки и сравните прямоугольники обеих карточек до и после загрузки на ширине 320, 768 и 1280 CSS-пикселей. Геометрия должна совпасть, горизонтальной прокрутки нет. Нажмите Add watch с клавиатуры: счётчик меняется с 9 до 10, фокус и карточки остаются на месте.

## Ограничения и диагностика

Это проверка геометрии локальных карточек, а не полевого CLS. На реальных маршрутах отдельно проверяйте шрифты, ленивые карточки, баннеры и диалоги. Некоторые сдвиги после пользовательского действия не входят в CLS, поэтому сравнивайте геометрию отдельно. Табличные цифры не фиксируют ширину при смене числа разрядов; резервируйте место заранее. `scrollbar-gutter` рассчитан на классические полосы прокрутки и не исправляет любые сдвиги в модалках.

## Источники

- [Layout shift guidance](https://web.dev/articles/optimize-cls)
- [HTML ID requirements](https://html.spec.whatwg.org/multipage/dom.html#the-id-attribute)
- [CSS Overflow: scrollbar gutter](https://drafts.csswg.org/css-overflow-3/#scrollbar-gutter-property)
