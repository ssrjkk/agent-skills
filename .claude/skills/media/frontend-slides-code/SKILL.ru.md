---
name: frontend-slides-code
description: "Соберите автономную HTML-презентацию с клавиатурой, работающей навигацией и печатью."
category: media
tags: [slides, presentations, media, frontend, html, css, svg]
models: [sonnet, opus, gpt-6, gemini-3, glm-5]
version: 1.1
created: 2026-10-28
updated: 2026-12-13
language: ru
original: frontend-slides-code
author: ssrjkk
---

# Frontend Slides as Code

> Один файл, без фреймворка и сети.

## Быстрый старт
Сохраните пример как `index.html` и откройте в браузере.

## Когда использовать
- Для внутреннего доклада, воркшопа или презентации с локальными схемами.
- Когда экран и печать нужно проверять отдельно.

## Лучшие практики
- Используйте нативные подписанные кнопки и не переключайте слайды автоматически. Не перехватывайте пробел кнопок или клавиши полей ввода.
- Используйте заголовки и область статуса; не прячьте полезные данные в картинках.
- Настраивайте разбиение на страницы отдельно от отображения на экране.

## Зависимости
Актуальный браузер. PDF создаёт браузер, внешний конвертер не нужен.

## Примеры
Пример из двух слайдов поддерживает стрелки, кнопки, прямые ссылки и печать. На узких экранах раскладка переносится, а не держит жёсткие пропорции.

`index.html`

```html
<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Queue lab</title>
<style>
  body { margin: 0; font: 1rem/1.5 system-ui, sans-serif; color: #172645; background: #eef3f8; }
  main, nav { max-width: 54rem; margin: 1rem auto; padding: 1rem; }
  .slide { background: white; padding: clamp(1rem, 5vw, 4rem); border: 1px solid #627493; }
  h2 { font-size: clamp(1.75rem, 5vw, 3rem); overflow-wrap: anywhere; }
  button { min-height: 44px; }
  :focus-visible { outline: 3px solid #173f80; }
  @page { size: A4 landscape; margin: 15mm; }
  @media print {
    body { background: white; }
    nav { display: none; }
    main { max-width: none; padding: 0; margin: 0; }
    .slide, .slide[hidden] { display: block !important; break-after: page; border: 0; }
    .slide:last-child { break-after: auto; }
  }
</style>
</head>
<body>
<main aria-label="Queue lab slides">
  <section class="slide" id="slide-1" aria-labelledby="title-1">
    <h2 id="title-1">Produce one message</h2>
    <p>Record the job ID before acknowledging the request.</p>
  </section>
  <section class="slide" id="slide-2" aria-labelledby="title-2" hidden>
    <h2 id="title-2">Consume one message</h2>
    <p>Check if the job already ran before recording the result.</p>
  </section>
</main>
<nav aria-label="Slide controls">
  <button id="previous">Previous slide</button>
  <button id="next">Next slide</button>
  <span id="status" role="status"></span>
</nav>
<script>
  const slides = [...document.querySelectorAll(".slide")];
  const status = document.querySelector("#status");
  let active = 0;

  function show(index, updateUrl = true) {
    active = Math.max(0, Math.min(slides.length - 1, index));
    slides.forEach((slide, i) => { slide.hidden = i !== active; });
    status.textContent = `Slide ${active + 1} of ${slides.length}`;
    if (updateUrl) history.replaceState(null, "", "#" + slides[active].id);
  }
  function fromHash() {
    show(slides.findIndex((s) => "#" + s.id === location.hash), false);
  }
  document.querySelector("#previous").addEventListener("click", () => show(active - 1));
  document.querySelector("#next").addEventListener("click", () => show(active + 1));
  window.addEventListener("hashchange", fromHash);
  window.addEventListener("keydown", (event) => {
    if (event.defaultPrevented || event.altKey || event.ctrlKey ||
        event.metaKey || event.shiftKey || event.target.closest?.("input, textarea, select, [contenteditable]")) return;
    if (event.key === "ArrowLeft" || event.key === "ArrowRight") {
      event.preventDefault();
      show(active + (event.key === "ArrowRight" ? 1 : -1));
    }
  });
  fromHash();
</script>
</body>
</html>
```

## По шагам
1. Переключите оба слайда кнопками и стрелками.
2. Откройте `#slide-2` напрямую и попробуйте неверный хеш.
3. Напечатайте презентацию и проверьте обе страницы.

## Проверка
Ожидается: неверный хеш показывает первый слайд; кнопки работают с клавиатуры; в печати видны оба слайда и нет навигации. Длинный слайд может потребовать ручного разбиения.

## Решение проблем
Если скрытый слайд не вошёл в PDF, проверьте переопределение `hidden` в печатных стилях. Если стрелки мешают полям ввода, сузьте условия обработчика.

[WAI carousel functionality](https://www.w3.org/WAI/tutorials/carousels/functionality/) · [Print CSS](https://developer.mozilla.org/en-US/docs/Web/CSS/Guides/Media_queries/Printing)
