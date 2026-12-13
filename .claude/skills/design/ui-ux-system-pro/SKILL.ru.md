---
name: ui-ux-system-pro
description: "Стройте дизайн-систему с семантическими токенами, проверяемым контрастом и состояниями по реальному поведению компонентов."
category: design
tags: [design-system, ui, ux, typography, accessibility, tokens, css, frontend]
models: [sonnet, opus, gpt-6, gemini-3, glm-5]
version: 1.1.0
created: 2026-10-28
updated: 2026-12-13
language: ru
original: ui-ux-system-pro
author: ssrjkk
---
# UI/UX-система: токены и состояния

## Когда использовать

- Общая система цветов, отступов, состояний и типографики для нескольких экранов.
- Изменение токенов темы без переписывания каждого компонента.

## Зависимости

Современный браузер, без сборки и без внешних шрифтов.

## Быстрый старт

Сохраните HTML как `index.html`, а CSS как `demo.css` в той же папке. Откройте HTML в браузере.

```html
<!doctype html>
<html lang="ru">
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>UI/UX-система: токены и состояния</title>
<link rel="stylesheet" href="demo.css">
<main>
  <h1>Действия панели</h1>
  <div class="actions">
    <button type="button" id="run">Запустить демо</button>
    <button type="button" id="export" disabled>Экспорт недоступен в демо</button>
  </div>
  <p>Пример без сохранения данных.</p>
  <p id="status" role="status"></p>
</main>
<script>
  const run = document.querySelector("#run");
  const statusText = document.querySelector("#status");
  run.addEventListener("click", () => {
    statusText.textContent = "Демо выполнено.";
  });
</script>
</html>
```

```css
*, *::before, *::after { box-sizing: border-box; }
:root {
  --canvas: #ffffff;
  --ink: #17251d;
  --accent: #14532d;
  --on-accent: #ffffff;
  --focus: #1646a0;
  --space-2: .5rem;
  --space-4: 1rem;
  --radius: .5rem;
  color-scheme: light;
}
@media (prefers-color-scheme: dark) {
  :root {
    --canvas: #14221a;
    --ink: #f0fff2;
    --accent: #a6f6b9;
    --on-accent: #10231a;
    --focus: #c9daff;
    color-scheme: dark;
  }
}
body { margin: 0; color: var(--ink); background: var(--canvas); font: 1rem/1.6 system-ui, sans-serif; }
main { max-inline-size: 48rem; padding: var(--space-4); margin-inline: auto; }
h1 { font-size: clamp(1.75rem, 1.35rem + 2vw, 2.75rem); line-height: 1.2; }
.actions { display: flex; flex-wrap: wrap; gap: var(--space-4); }
button {
  min-inline-size: 44px;
  min-block-size: 44px;
  border: 1px solid var(--accent);
  border-radius: var(--radius);
  padding: var(--space-2) var(--space-4);
  background: var(--accent);
  color: var(--on-accent);
  font: inherit;
}
button:hover:not(:disabled) { text-decoration: underline; }
button:active:not(:disabled) { text-decoration-thickness: .15em; }
button:focus-visible { outline: 3px solid var(--focus); outline-offset: 3px; }
button:disabled { background: var(--canvas); color: var(--ink); border-style: dashed; }
```

## Примеры

```python
import re

def contrast(foreground: str, background: str) -> float:
    # Opaque, six-digit sRGB colors only; compare before rounding.
    def luminance(color: str) -> float:
        if not re.fullmatch(r"#[0-9a-fA-F]{6}", color):
            raise ValueError("Expected #RRGGBB")
        srgb = [int(color[i:i + 2], 16) / 255 for i in (1, 3, 5)]
        r, g, b = [
            value / 12.92 if value <= 0.04045 else ((value + 0.055) / 1.055) ** 2.4
            for value in srgb
        ]
        return 0.2126 * r + 0.7152 * g + 0.0722 * b

    lighter, darker = sorted([luminance(foreground), luminance(background)], reverse=True)
    return (lighter + 0.05) / (darker + 0.05)
```

```text
Кнопка: обычное состояние, наведение, фокус, нажатие, недоступность.
Запрос (если есть): ожидание, успех, ошибка с повтором.
Результат (если есть): данные, пустой результат или отсутствие доступа.
```

Проверяйте фактические пары текста и фона. Для прозрачности, градиентов и изображений расчёт по именам токенов недостаточен.

## Пошагово

1. Отделите базовые значения от семантических токенов поверхности, текста, действия и фокуса.
2. Проверьте реальные пары: 4.5:1 для обычного текста и 3:1 для крупного по определению WCAG. Не округляйте до сравнения. Для необходимой нетекстовой информации действуют отдельные правила, включая контраст 3:1 с соседними цветами.
3. Используйте 44px как локальную цель удобства, а не как минимум WCAG 2.2 AA: критерий 2.5.8 задаёт 24×24 CSS px с исключениями.
4. Разведите состояния элемента, запроса и результата. Нативная disabled-кнопка не входит в Tab-порядок; видимо объясните недоступность.
5. Проверьте клавиатуру, светлую и тёмную тему, узкую ширину, масштаб, принудительные цвета и платформы пользователя.

## Проверка

- Автотест снимает фактические цвета поверхности и кнопки в обеих темах, проверяет заявленные пары и размеры работающей кнопки.
- На 320 и 1280 CSS px Enter запускает действие и обновляет статус; кнопка экспорта отключена.
- Это выборочная проверка Chromium, без аудита экранным диктором, принудительных цветов и полного соответствия WCAG.

## Устранение неполадок

- Контраст не проходит: исправьте семантическую пару, а не единичный экземпляр компонента.
- Ошибка теряется: покажите понятное сообщение рядом с источником и способ восстановления.
- Тема обновилась не везде: уберите жёсткие цвета из компонентов и проверьте вложенные поверхности.

## Первоисточники

- [W3C/WAI: Contrast (Minimum)](https://www.w3.org/WAI/WCAG22/Understanding/contrast-minimum.html)
- [W3C/WAI: Non-text Contrast](https://www.w3.org/WAI/WCAG22/Understanding/non-text-contrast.html)
- [WCAG 2.2: relative luminance](https://www.w3.org/TR/WCAG22/#dfn-relative-luminance)
- [W3C/WAI: Target Size (Minimum)](https://www.w3.org/WAI/WCAG22/Understanding/target-size-minimum.html)
- [W3C/WAI: Focus Visible](https://www.w3.org/WAI/WCAG22/Understanding/focus-visible.html)
