---
name: typography-scale
description: "Постройте плавную шкалу шрифтовых размеров с проверенными размерами, читаемой длиной строки, безопасным переносом и стабильной загрузкой шрифтов."
category: design
tags: [typography, design, css, fluid-type, clamp, accessibility, frontend]
models: [sonnet, opus, gpt-6, gemini-3, glm-5]
version: 1.0.0
created: 2026-12-21
updated: 2026-12-21
language: ru
original: typography-scale
author: ssrjkk
---

# Шкала типографики

> Дешёвая типографика — это слишком много размеров, строки во всю ширину экрана и заголовки, ломающиеся посреди слова.

## Быстрый старт
1. Выберите от пяти до семи ступеней от display до подписи и зафиксируйте минимальный размер на 320 px и максимальный на 1280 px.
2. Сгенерируйте плавные значения `clamp()` примером на Python, вставьте их как кастомные свойства в `scale.css` и подключите стили из `index.html`.
3. Запустите аудит и проверьте образец на 320 px, 1280 px и при масштабе 200 %: основной текст не меньше 16 px, нет переполнений и висячих слов.

## Когда использовать
- Когда заголовки получают размеры в пикселях на глаз, основной текст меньше 16 px, а на одной странице смешаны шесть размеров без системы.
- Когда нужен плавный `clamp()` без магических чисел, ломающихся на телефонах и на широких экранах.
- Когда длинные слова, URL или переводы вылезают из кнопок и карточек, а веб-шрифт сдвигает раскладку после загрузки.
- Для цветовых пар и состояний компонентов смотрите `design/ui-ux-system-pro`; для выразительных акцидентных шрифтов в стиле бренда — `design/design-taste-direction`.

## Лучшие практики
- **Мало ступеней, строгие роли.** Держите 5–7 размеров (display, h1, h2, h3, body, small) и дайте каждому одну работу. Если появляется новый размер, он заменяет старый, а не добавляется в шкалу.
- **Плавность между двумя якорями.** Используйте `clamp(min, intercept + slope * 100vw, max)`, посчитанный из размеров на 320 px и 1280 px: `slope = (max - min) / 960`, `intercept = min - slope * 320`. Ниже 320 px и выше 1280 px ступень остаётся постоянной.
- **Корень в `rem`, основной текст от 16 px.** Никогда не ставьте `html { font-size: 62.5% }` и не отключайте масштабирование; размеры в `rem` уважают настройку браузера пользователя. Мелкий текст — не ниже 12 px, у подписей межстрочный около 1.45.
- **Межстрочный следует за размером.** Плотный интерлиньяж (1.05–1.25) для заголовков, 1.5–1.6 для основного текста; для длинных абзацев — не больше 1.6. Храните пару «размер + межстрочный» в одном файле токенов.
- **Длина строки и переносы.** Ограничивайте основной текст примерно 45–75 символами (`max-inline-size: 62ch`); `text-wrap: balance` — для заголовков, `text-wrap: pretty` — для абзацев, `overflow-wrap: anywhere` — только для URL и идентификаторов. Проверяйте реальные длинные слова на языках, которые поставляете.
- **Цифры и детали.** Используйте `font-variant-numeric: tabular-nums` для таблиц, таймеров и счётчиков, чтобы цифры не дёргались; не трогайте `letter-spacing` в основном тексте и поджимайте только крупные заголовки (`-0.01em`…`-0.02em`).
- **Стабильная загрузка шрифтов.** Предпочитайте системные шрифты; если веб-шрифт нужен, разместите его у себя, сделайте сабсет, используйте `font-display: swap`, предзагружайте только начертание первого экрана и настройте метрически близкий запасной шрифт через `size-adjust`, `ascent-override` и `descent-override`, чтобы уменьшить сдвиг раскладки. Не загружайте пять насыщенностей.
- **Проверяйте масштаб и перекомпоновку.** При масштабе 200 % и ширине 320 px текст должен читаться без горизонтальной прокрутки; шкала не должна обрезаться в кнопках, вкладках и таблицах.

## Зависимости
Для образца нужен современный браузер. Генератору и аудиту нужен Python 3.10+ и никаких пакетов.

## Примеры

Шкала в числах (минимум на 320 px, максимум на 1280 px):

```text
step     320 px   1280 px   line-height   use
display  40       72        1.05          one statement per page
h1       32       52        1.10          page title
h2       25       36        1.15          section title
h3       20       26        1.25          subsection or card title
body     17       19        1.60          running text, measure 45-75ch
small    14       15        1.45          captions, legal text, URLs
```

Генератор, который печатает CSS-переменные и проверяет шкалу:

```python
BREAKPOINTS = (320, 1280)
STEPS = (
    # name, px at 320, px at 1280, line-height
    ("display", 40, 72, 1.05),
    ("h1", 32, 52, 1.10),
    ("h2", 25, 36, 1.15),
    ("h3", 20, 26, 1.25),
    ("body", 17, 19, 1.60),
    ("small", 14, 15, 1.45),
)


def num(value: float) -> str:
    return f"{value:.4f}".rstrip("0").rstrip(".")


def fluid(min_px: float, max_px: float, low: int = 320, high: int = 1280) -> str:
    slope = (max_px - min_px) / (high - low)
    intercept = min_px - slope * low
    return f"clamp({num(min_px / 16)}rem, {num(intercept / 16)}rem + {num(slope * 100)}vw, {num(max_px / 16)}rem)"


def size_at(name: str, width: int) -> float:
    _, low_px, high_px, _ = next(step for step in STEPS if step[0] == name)
    low, high = BREAKPOINTS
    slope = (high_px - low_px) / (high - low)
    return min(high_px, max(low_px, low_px + slope * (width - low)))


def audit() -> list[str]:
    problems: list[str] = []
    for width in (320, 768, 1280):
        sizes = [size_at(step[0], width) for step in STEPS]
        if len(set(sizes)) != len(sizes) or sizes != sorted(sizes, reverse=True):
            problems.append(f"{width}px: steps are not strictly decreasing")
    if size_at("body", 320) < 16:
        problems.append("body text falls below 16px")
    if size_at("small", 320) < 12:
        problems.append("small text falls below 12px")
    return problems


if __name__ == "__main__":
    for name, low_px, high_px, _ in STEPS:
        print(f"--text-{name}: {fluid(low_px, high_px)};")
    print("OK" if not audit() else "\n".join(audit()))
```

`scale.css`: кастомные свойства — вывод генератора; правила ниже связывают каждую ступень с межстрочным, длиной строки и переносами.

```css
:root {
  /* Fluid steps: minimum at 320 px, maximum at 1280 px; generated by the Python example. */
  --text-display: clamp(2.5rem, 1.8333rem + 3.3333vw, 4.5rem);
  --text-h1: clamp(2rem, 1.5833rem + 2.0833vw, 3.25rem);
  --text-h2: clamp(1.5625rem, 1.3333rem + 1.1458vw, 2.25rem);
  --text-h3: clamp(1.25rem, 1.125rem + 0.625vw, 1.625rem);
  --text-body: clamp(1.0625rem, 1.0208rem + 0.2083vw, 1.1875rem);
  --text-small: clamp(0.875rem, 0.8542rem + 0.1042vw, 0.9375rem);
  --measure: 62ch;
}
*, *::before, *::after { box-sizing: border-box; }
body { margin: 0; padding: 1.25rem; font: 400 var(--text-body)/1.6 system-ui, sans-serif; color: #16202c; background: #fbfaf6; }
main { max-inline-size: 44rem; margin-inline: auto; }
h1 { font-size: var(--text-display); line-height: 1.05; letter-spacing: -0.02em; margin: 0 0 1rem; text-wrap: balance; }
.lead { font-size: var(--text-h3); line-height: 1.4; max-inline-size: 48ch; text-wrap: pretty; }
h2 { font-size: var(--text-h2); line-height: 1.15; margin: 2.5rem 0 .5rem; text-wrap: balance; }
h3 { font-size: var(--text-h3); line-height: 1.25; margin: 1.5rem 0 .35rem; }
p, li { max-inline-size: var(--measure); text-wrap: pretty; }
.url { font-family: ui-monospace, monospace; font-size: var(--text-small); overflow-wrap: anywhere; }
table { border-collapse: collapse; font-variant-numeric: tabular-nums; }
th, td { padding: .35rem 1.25rem .35rem 0; text-align: start; border-block-end: 1px solid #77839a; }
.numeric { font-variant-numeric: tabular-nums; }
.small { font-size: var(--text-small); line-height: 1.45; color: #4d5868; }
:focus-visible { outline: 3px solid #1b4fd8; outline-offset: 2px; }
```

`index.html`: образец использует каждую ступень по разу и включает длинный URL, таблицу с цифрами и подпись.

```html
<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Field notes: type scale specimen</title>
<link rel="stylesheet" href="scale.css">
</head>
<body>
<main>
  <h1>Field notes from the tide gauge</h1>
  <p class="lead">A small station logs water level every ten minutes and publishes one honest chart.</p>
  <h2>What the gauge measures</h2>
  <p>Two sensors sample the same stilling well. When they disagree by more than 15 mm for three readings, the station flags the hour instead of averaging the gap away.</p>
  <h3>Flag rule</h3>
  <p>A flagged hour stays in the chart with a marker; it is never smoothed into the neighbouring readings.</p>
  <p class="url">Raw feed: https://tide.example.org/stations/north-pier/readings/2026-12-21T09-40-00Z.json</p>
  <h2>Latest readings</h2>
  <table>
    <thead><tr><th scope="col">Time (UTC)</th><th scope="col">Level, mm</th></tr></thead>
    <tbody><tr><td>09:40</td><td class="numeric">1 284</td></tr><tr><td>09:50</td><td class="numeric">1 291</td></tr></tbody>
  </table>
  <p class="small">Prototype data. The station identifier is withheld in this specimen.</p>
</main>
</body>
</html>
```

## По шагам
1. Снимите текущие размеры через инспектор браузера; отметьте те, что делают одну работу, и объедините их.
2. Выберите якоря: основной текст 16–19 px, display — насколько позволяет контент, всего 5–7 ступеней.
3. Заполните таблицу `STEPS` размером на 320 px, размером на 1280 px и межстрочным; запустите генератор и вставьте напечатанные свойства `--text-*` в `scale.css`.
4. Запустите `python scale.py` и добейтесь `OK`; если ступень схлопывается или основной текст ниже 16 px, меняйте числа, а не аудит.
5. Применяйте размеры только через кастомные свойства; добавьте `max-inline-size: var(--measure)`, `text-wrap` и `overflow-wrap` из таблицы стилей.
6. Если используется веб-шрифт, разместите его у себя, сделайте сабсет, задайте `font-display: swap` и метрически близкий запасной шрифт; сравните холодную и тёплую загрузку на сдвиг раскладки.
7. Проверьте образец на 320 px, 768 px, 1280 px и при масштабе 200 % с самыми длинными реальными строками; убедитесь в табличных цифрах таблицы.

## Валидация
- Генератор печатает одну строку `clamp()` на ступень и `OK`; таблица стилей содержит ровно эти объявления.
- `size_at()` даёт минимум на 320 px и максимум на 1280 px, а размеры строго убывают от display к small на каждой проверяемой ширине.
- Основной текст никогда не ниже 16 px, подписи — не ниже 12 px; текст использует `rem`-переменные, поэтому увеличенный шрифт браузера масштабирует страницу.
- Абзацы останавливаются на `62ch`, заголовки используют `text-wrap: balance`, длинный URL переносится без горизонтальной прокрутки, цифры в таблице табличные.
- Это статический аудит и браузерный образец, а не полный кроссбраузерный набор визуальных регрессий.

## Решение проблем
- Текст продолжает уменьшаться ниже 16 px на телефонах: слишком мал `min` или у `html` задан размер в процентах; исправьте якорь, а не отдельные компоненты.
- Заголовок переносится с одним осиротевшим словом: сократите заголовок, уменьшите ступень или дайте сработать `text-wrap: balance`, прежде чем сужать контейнер.
- Раскладка сдвигается при загрузке веб-шрифта: добавьте запасное начертание с `size-adjust` и `ascent-override` под реальный шрифт и предзагружайте только начертание первого экрана.
- Цифры дёргаются в счётчиках и таблицах: примените `font-variant-numeric: tabular-nums` к числовым ячейкам и живым счётчикам.
- Длинный URL или немецкое сложное слово ломает карточку: используйте `overflow-wrap: anywhere` только на этом элементе; не включайте переносы по слогам для всех абзацев.

## Первоисточники
- [MDN: clamp()](https://developer.mozilla.org/en-US/docs/Web/CSS/clamp) · [MDN: text-wrap](https://developer.mozilla.org/en-US/docs/Web/CSS/text-wrap) · [MDN: overflow-wrap](https://developer.mozilla.org/en-US/docs/Web/CSS/overflow-wrap)
- [MDN: font-variant-numeric](https://developer.mozilla.org/en-US/docs/Web/CSS/font-variant-numeric) · [MDN: line-height](https://developer.mozilla.org/en-US/docs/Web/CSS/line-height)
- [MDN: font-display](https://developer.mozilla.org/en-US/docs/Web/CSS/@font-face/font-display) · [MDN: size-adjust](https://developer.mozilla.org/en-US/docs/Web/CSS/@font-face/size-adjust)
- [W3C/WAI: Resize Text (SC 1.4.4)](https://www.w3.org/WAI/WCAG22/Understanding/resize-text.html) · [Reflow (SC 1.4.10)](https://www.w3.org/WAI/WCAG22/Understanding/reflow.html) · [Text Spacing (SC 1.4.12)](https://www.w3.org/WAI/WCAG22/Understanding/text-spacing.html)
