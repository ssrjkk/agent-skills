---
name: landing-page-pro
description: "Проектируйте лендинги с ясным предложением, честными доказательствами, доступными действиями и проверяемой гипотезой."
category: design
tags: [design, engineering, russian]
models: [sonnet, opus]
version: "1.0"
language: ru
original: landing-page-pro
author: ssrjkk
---
# Лендинг: от предложения до проверки

## Когда использовать

- Маркетинговая страница, первый экран, блок цены или разбор конверсии.
- Начните с задачи посетителя, а дизайн и анимации выбирайте после неё.

## Зависимости

Современный браузер, без сборки и без внешних шрифтов.

## Быстрый старт

Сохраните HTML как `index.html`, а CSS как `demo.css` в той же папке. Откройте HTML в браузере.

```html
<!doctype html>
<html lang="ru">
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Лендинг: от предложения до проверки</title>
<link rel="stylesheet" href="demo.css">
<a class="skip" href="#main">К содержанию</a>
<main id="main" tabindex="-1">
  <header class="hero"><h1>Чек-лист перед публикацией</h1><p>Проверьте главное действие, мобильную версию и тексты перед публикацией страницы.</p><a class="cta" href="#checklist">Открыть чек-лист</a></header>
  <section aria-labelledby="checklist">
    <h2 id="checklist">Три проверки</h2><ol><li>Проверьте главное действие с клавиатуры.</li><li>Откройте страницу на узком экране.</li><li>Подтвердите источник каждого утверждения.</li></ol>
  </section>
  <details><summary>Нужен ли аккаунт?</summary><p>Нет. Чек-лист доступен прямо здесь.</p></details>
</main>
</html>
```

```css
*, *::before, *::after { box-sizing: border-box; }
body { margin: 0; font: 1rem/1.6 system-ui, sans-serif; color: #15201b; background: #fff; }
main { max-inline-size: 66rem; margin-inline: auto; padding: 1.25rem; }
h1 { font-size: clamp(1.75rem, 1.2rem + 2vw, 3rem); line-height: 1.15; }
:focus-visible { outline: 3px solid #1546a0; outline-offset: 3px; }

.skip { position: absolute; inset-block-start: 0; padding: .5rem; background: #fff; }
.skip:not(:focus) { clip-path: inset(50%); inline-size: 1px; block-size: 1px; padding: 0; overflow: hidden; }
.hero { padding-block: clamp(2rem, 8vw, 5rem); }
.hero p { max-inline-size: 62ch; }
.cta { display: inline-flex; align-items: center; min-block-size: 44px; padding: .5rem 1rem; border-radius: .5rem; color: #fff; background: #126039; }
.cta:hover { background: #0b4528; }
summary { cursor: pointer; min-block-size: 44px; padding: .5rem 0; }
```

## Примеры

```text
Действие: открыть чек-лист.
Аудитория: команда выпускает первую страницу продукта.
Предложение: чек-лист без регистрации.
Доказательство: сам чек-лист, без вымышленных отзывов.
Гипотеза: человек находит следующий шаг без подсказки.
```

```text
Событие: фактическое выполнение действия, не всякий клик.
Знаменатель: допустимые сессии за период.
Сегмент: источник трафика и класс устройства.
Заранее определите окно, исключения и метод сравнения.
```

## Пошагово

1. Одним сообщением уточните аудиторию, предложение, действие, возражения и доступные доказательства.
2. Сведите заголовок и действие к одному тезису. Дайте вторичным ссылкам отдельную роль, не запрещая их полностью.
3. Поставьте проверяемые доказательства рядом с обещанием. Не выдумывайте цифры и логотипы.
4. Используйте ссылку для перехода, кнопку для действия. Если есть форма, предусмотрите ошибки, повтор и подтверждение; простой ссылке эти состояния не нужны.
5. Для релиза добавьте точные title и description, проверьте язык, смысловые заголовки и индексирование. Метаданные не гарантируют место в поиске. Эффект подтверждайте данными, а не успешной сборкой.

## Проверка

- Tab обнаруживает ссылку пропуска и рамку фокуса. Enter на CTA открывает реальный якорь, а нативный FAQ работает с клавиатуры.
- На 320 и 1280 CSS px нет горизонтальной прокрутки. Это не заменяет тест масштабирования и устройств.
- Метрики Core Web Vitals берите из полевых данных, лабораторные замеры используйте для диагностики. Демо не проверяет конверсию, SEO или соответствие WCAG.

## Устранение неполадок

- Основная ссылка не работает: проверьте уникальность id и прямое открытие URL с якорем.
- Текст не помещается: снимите фиксированную высоту и испытайте длинную локализацию.
- Нет подтверждённых отзывов: покажите продукт или образец результата.

## Первоисточники

- [WHATWG: links](https://html.spec.whatwg.org/multipage/links.html)
- [WHATWG: native details](https://html.spec.whatwg.org/multipage/interactive-elements.html#the-details-element)
- [Google Search Central: title links](https://developers.google.com/search/docs/appearance/title-link)
- [Google: Web Vitals field and lab guidance](https://web.dev/articles/vitals)
- [W3C/WAI: Reflow](https://www.w3.org/WAI/WCAG22/Understanding/reflow.html)

Структура процесса сборки требований адаптирована из [landing-page-design](https://github.com/elayadesign/ai-design-skills), автор elayadesign (MIT).
