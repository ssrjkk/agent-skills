---
name: dark-mode-tokens
description: "Спроектируйте настоящую тёмную тему с семантическими цветовыми токенами, проверенными на контраст парами в обоих режимах и предсказуемым переключением темы."
category: design
tags: [dark-mode, theming, design-tokens, color, contrast, css, accessibility]
models: [sonnet, opus, gpt-6, gemini-3, glm-5]
version: 1.0.0
created: 2026-12-21
updated: 2026-12-21
language: ru
original: dark-mode-tokens
author: ssrjkk
---

# Токены тёмной темы

> Тёмная тема — это не инверсия цветов. Это вторая палитра с теми же семантическими именами и собственным доказательством контраста.

## Быстрый старт
1. Сначала назовите семантические токены: поверхности, текст, граница, акцент, фокус и статусные цвета. Компоненты могут ссылаться только на эти имена.
2. Задайте светлое и тёмное значение каждому токену и прогоните аудит контраста из раздела «Примеры» по обеим палитрам.
3. Отдайте `theme.css` с парами `light-dark()`, подключите системную настройку по умолчанию и необязательный сохраняемый переключатель, затем повторите аудит и проверьте оба режима в браузере.

## Когда использовать
- Когда «тёмная тема» сейчас — это `filter: invert(1)`, захардкоженные hex в компонентах или чисто белый текст на чисто чёрном фоне.
- Когда продукту нужен переключатель темы, который уважает системную настройку, переживает перезагрузку и не мигает чужой темой при первой отрисовке.
- Когда статусные цвета, границы и кольца фокуса проверяли только в светлой палитре.
- Для системы токенов вокруг тем смотрите `design/ui-ux-system-pro`; для выбора направления палитры — `design/design-taste-direction`; для цветовой науки за решениями — внешний skill `color-expert` из `design/design-reference-stack`.

## Лучшие практики
- **Семантические имена, два значения.** Компоненты используют `--surface`, `--surface-raised`, `--ink`, `--ink-muted`, `--border`, `--accent`, `--on-accent`, `--focus`, `--danger`, `--success`, `--warning`; примитивы (`--blue-600`) никогда не появляются в правилах компонентов. Одна пара `light-dark(light, dark)` на токен держит обе палитры в одном месте.
- **Проектируйте тёмную тему осознанно.** Используйте глубокие тонированные поверхности (около `#0f141b`–`#1a222d`) вместо чистого чёрного и не белые чернила (`#e9eef5`) вместо `#ffffff`, чтобы уменьшить ореол. Приподнятость в тёмной теме — более светлая ступень поверхности плюс граница, а не более тяжёлая тень.
- **Доказывайте каждую пару.** Проверяйте реальные пары токенов формулой контраста WCAG: 4.5:1 для основного текста, 3:1 для крупного текста, индикаторов фокуса, значимых границ и иконок. Приглушённый текст должен проходить 4.5:1 на каждой поверхности, где он встречается, включая приподнятые карточки.
- **Меняйте не только светлоту, но и оттенок.** Акценту и статусным цветам нужны отдельные тёмные значения (например, более светлый синий на тёмной поверхности с тёмным текстом сверху). Проверьте тексты danger, success и warning в обеих темах.
- **Сообщите браузеру схему.** Ставьте `color-scheme: light dark` на `:root` и переопределяйте на `light` или `dark`, когда пользователь выбрал тему; это чинит нативные элементы управления, скроллбары и виджеты форм.
- **Сначала система, потом переключатель.** По умолчанию — `prefers-color-scheme`; ручной выбор ставит `data-theme` на `<html>`, сохраняется в `localStorage` внутри `try/catch` (хранилище могут заблокировать) и применяется маленьким inline-скриптом в `<head>` до первой отрисовки, чтобы не было вспышки. Кнопка-переключатель — с фиксированной подписью и `aria-pressed`.
- **Проверьте то, что не покрыто цветом.** Изображения и иллюстрации, графики, блоки кода, тени, оверлеи и отключённые состояния: смотрите каждое в обоих режимах. В режиме forced-colors полагайтесь на системные цвета и границы, а не на фоновые изображения.
- **Тестируйте состояния в обеих темах.** Hover, focus-visible, active, disabled, ошибка и загрузка должны оставаться различимыми на светлых и тёмных поверхностях.

## Зависимости
Современный браузер с поддержкой `light-dark()` (или запасной вариант с переопределением токенов для старых). Аудиту нужен Python 3.10+ и никаких пакетов.

## Примеры

Контракт токенов: у каждого имени есть светлое и тёмное значение, а компоненты используют только эти имена.

```text
token           role                                     light     dark
--surface       page background                          #ffffff   #0f141b
--surface-raised cards, menus, inputs on the page        #f3f5f8   #1a222d
--ink           primary text                             #131820   #e9eef5
--ink-muted     secondary text and metadata              #4d5868   #a9b5c6
--border        dividers and control outlines            #7d8999   #62728a
--accent        primary action fill                      #1b4fd8   #93b7ff
--on-accent     text and icons on the accent             #ffffff   #0a1730
--focus         focus ring on both surfaces              #1b4fd8   #f2c94c
--danger        error text                               #b42318   #ff9d92
--success       success text                             #116944   #6fe0a6
--warning       warning text                             #8a4b00   #f3c46b
```

Аудит контраста для обеих палитр: код выхода 1 называет каждую проваленную пару и нужное ей отношение.

```python
import re

THEMES = {
    "light": {
        "surface": "#ffffff", "surface-raised": "#f3f5f8", "ink": "#131820", "ink-muted": "#4d5868",
        "border": "#7d8999", "accent": "#1b4fd8", "on-accent": "#ffffff", "focus": "#1b4fd8",
        "danger": "#b42318", "success": "#116944", "warning": "#8a4b00",
    },
    "dark": {
        "surface": "#0f141b", "surface-raised": "#1a222d", "ink": "#e9eef5", "ink-muted": "#a9b5c6",
        "border": "#62728a", "accent": "#93b7ff", "on-accent": "#0a1730", "focus": "#f2c94c",
        "danger": "#ff9d92", "success": "#6fe0a6", "warning": "#f3c46b",
    },
}

PAIRS = (
    # foreground token, background token, minimum ratio (WCAG 2.2: 4.5 for text, 3 for non-text)
    ("ink", "surface", 4.5), ("ink", "surface-raised", 4.5),
    ("ink-muted", "surface", 4.5), ("ink-muted", "surface-raised", 4.5),
    ("on-accent", "accent", 4.5), ("focus", "surface", 3.0), ("focus", "surface-raised", 3.0),
    ("border", "surface", 3.0), ("danger", "surface", 4.5), ("success", "surface", 4.5), ("warning", "surface", 4.5),
)


def contrast(foreground: str, background: str) -> float:
    def luminance(color: str) -> float:
        if not re.fullmatch(r"#[0-9a-fA-F]{6}", color):
            raise ValueError("Expected #RRGGBB")
        channels = [int(color[i:i + 2], 16) / 255 for i in (1, 3, 5)]
        r, g, b = [v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4 for v in channels]
        return 0.2126 * r + 0.7152 * g + 0.0722 * b

    high, low = sorted((luminance(foreground), luminance(background)), reverse=True)
    return (high + 0.05) / (low + 0.05)


def audit(themes: dict[str, dict[str, str]]) -> list[str]:
    problems: list[str] = []
    for theme, tokens in themes.items():
        for fg, bg, minimum in PAIRS:
            missing = fg if fg not in tokens else bg if bg not in tokens else None
            if missing:
                problems.append(f"{theme}: missing token {missing}")
                continue
            ratio = contrast(tokens[fg], tokens[bg])
            if ratio < minimum:
                problems.append(f"{theme}: {fg} on {bg} is {ratio:.2f}:1, needs {minimum}:1")
    return problems


if __name__ == "__main__":
    problems = audit(THEMES)
    print("\n".join(problems) if problems else "All token pairs pass")
    raise SystemExit(1 if problems else 0)
```

`theme.css`: одна пара `light-dark()` на токен, схема следует системе, пока пользователь не выбрал своё, а компоненты читают только семантические имена.

```css
:root {
  color-scheme: light dark;
  --surface: light-dark(#ffffff, #0f141b);
  --surface-raised: light-dark(#f3f5f8, #1a222d);
  --ink: light-dark(#131820, #e9eef5);
  --ink-muted: light-dark(#4d5868, #a9b5c6);
  --border: light-dark(#7d8999, #62728a);
  --accent: light-dark(#1b4fd8, #93b7ff);
  --on-accent: light-dark(#ffffff, #0a1730);
  --focus: light-dark(#1b4fd8, #f2c94c);
  --danger: light-dark(#b42318, #ff9d92);
  --success: light-dark(#116944, #6fe0a6);
  --warning: light-dark(#8a4b00, #f3c46b);
}
:root[data-theme="light"] { color-scheme: light; }
:root[data-theme="dark"] { color-scheme: dark; }
*, *::before, *::after { box-sizing: border-box; }
body { margin: 0; background: var(--surface); color: var(--ink); font: 1rem/1.6 system-ui, sans-serif; }
main { max-inline-size: 44rem; margin-inline: auto; padding: 1.25rem; }
h1 { font-size: 1.6rem; line-height: 1.2; }
.muted { color: var(--ink-muted); }
.card { background: var(--surface-raised); border: 1px solid var(--border); border-radius: .75rem; padding: 1rem; margin-block: 1rem; }
.badge { display: inline-block; padding: .15rem .55rem; border-radius: 999px; border: 1px solid currentColor; font-size: .875rem; }
.success { color: var(--success); }
.warning { color: var(--warning); }
button { min-block-size: 44px; min-inline-size: 44px; padding: .5rem 1.1rem; border-radius: .5rem; border: 1px solid var(--accent); background: var(--accent); color: var(--on-accent); font: inherit; cursor: pointer; }
button:focus-visible { outline: 3px solid var(--focus); outline-offset: 2px; }
button[aria-pressed="true"] { border-style: double; border-width: 3px; }
```

`index.html`: inline-скрипт применяет сохранённый выбор до первой отрисовки; без сохранённого выбора используется системная тема, и переключатель стартует в соответствующем состоянии.

```html
<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Dark mode tokens: specimen</title>
<link rel="stylesheet" href="theme.css">
<script>
  // Apply the saved choice before first paint so the page never flashes the wrong theme.
  try {
    const saved = localStorage.getItem("theme");
    if (saved === "light" || saved === "dark") document.documentElement.dataset.theme = saved;
  } catch (error) {
    /* storage can be blocked; the system preference still applies */
  }
</script>
</head>
<body>
<main>
  <h1>Reading list</h1>
  <p class="muted">The toggle stores your choice on this device. With no choice, the system theme applies.</p>
  <button type="button" id="theme-toggle" aria-pressed="false">Dark theme</button>
  <p id="status" role="status"></p>
  <section class="card" aria-labelledby="card-title">
    <h2 id="card-title">The Quiet Channel</h2>
    <p class="muted">12 articles · last updated 21 December 2026</p>
    <p>Surfaces step up from the page instead of shadows: raised cards are lighter in dark mode and darker in light mode.</p>
    <p><span class="badge success">Synced</span> <span class="badge warning">Check source</span></p>
  </section>
</main>
<script>
  const root = document.documentElement;
  const toggle = document.querySelector("#theme-toggle");
  const status = document.querySelector("#status");
  const media = matchMedia("(prefers-color-scheme: dark)");

  function currentTheme() {
    return root.dataset.theme || (media.matches ? "dark" : "light");
  }

  function syncButton() {
    toggle.setAttribute("aria-pressed", String(currentTheme() === "dark"));
  }

  toggle.addEventListener("click", () => {
    const next = currentTheme() === "dark" ? "light" : "dark";
    root.dataset.theme = next;
    try { localStorage.setItem("theme", next); } catch (error) { /* storage blocked */ }
    status.textContent = next === "dark" ? "Dark theme applied and saved on this device." : "Light theme applied and saved on this device.";
    syncButton();
  });

  media.addEventListener("change", syncButton);
  syncButton();
</script>
</body>
</html>
```

## По шагам
1. Выпишите каждый цвет, который интерфейс использует сегодня, и сопоставьте его семантическому токену; удалите hex из компонентов.
2. Заполните светлую и тёмную колонки в таблице токенов, проектируя тёмные поверхности, чернила и акценты отдельно, а не инверсией.
3. Запустите аудит контраста; правьте токены, пока обе палитры не пройдут каждую пару, включая приглушённый текст на приподнятых поверхностях.
4. Напишите `theme.css` с одной парой `light-dark()` на токен и `color-scheme`; компоненты читают только семантические имена.
5. Добавьте скрипт до отрисовки, сохранение выбора и переключатель с фиксированной подписью и `aria-pressed`; убедитесь в системной теме по умолчанию и отсутствии вспышки при перезагрузке.
6. Проверьте результат в обеих темах на 320 px и десктопной ширине: кольца фокуса, бейджи, границы, изображения и отключённые состояния.
7. Повторяйте аудит после любого изменения палитры; записывайте прошедшие отношения в pull request или дизайн-спеку.

## Валидация
- Аудит завершается с кодом 0 и `All token pairs pass` для обеих тем и с кодом 1, называя пару и отношение, если значение затемнили или осветлили ниже минимума.
- Каждый токен в `theme.css` имеет те же светлое и тёмное значения, что и проверенная таблица; ни одно правило компонента не использует сырой hex.
- Без сохранённого выбора страница следует `prefers-color-scheme`; после переключения выбор переживает перезагрузку, `aria-pressed` соответствует активной теме, а первая отрисовка показывает сохранённую тему.
- Основной текст — не ниже 4.5:1, кольца фокуса, границы и иконки — не ниже 3:1 относительно поверхностей, на которых они находятся, в обоих режимах.
- Это проверка контраста на уровне токенов и браузерный образец, а не аудит скринридером, forced-colors или полное соответствие WCAG.

## Решение проблем
- Страница мигает белым перед тёмной темой: сохранённую тему нужно читать inline-скриптом в `<head>` до первой отрисовки стилей, а не отложенным модулем в конце `<body>`.
- Нативные select и скроллбары остаются светлыми в тёмной теме: задайте `color-scheme` на `:root` для каждой темы; одного `light-dark()` недостаточно.
- Приглушённый текст проходит на странице, но падает на карточках: проверьте `--ink-muted` и на `--surface-raised` и поднимите его светлоту в тёмной теме.
- Тени исчезают на тёмных поверхностях: разделяйте слои более светлой ступенью поверхности и границей в 1 px вместо большой тени.
- Токена нет в тёмной палитре: держите оба значения в одной паре `light-dark()`, чтобы отсутствующая половина падала громко, а не превращалась в светлый текст.
- Старые браузеры не поддерживают `light-dark()`: дайте запасное переопределение кастомных свойств для `[data-theme="dark"]` и внутри `@media (prefers-color-scheme: dark)`.

## Первоисточники
- [W3C/WAI: Contrast (Minimum) (SC 1.4.3)](https://www.w3.org/WAI/WCAG22/Understanding/contrast-minimum.html) · [Non-text Contrast (SC 1.4.11)](https://www.w3.org/WAI/WCAG22/Understanding/non-text-contrast.html)
- [MDN: light-dark()](https://developer.mozilla.org/en-US/docs/Web/CSS/Reference/Values/color_value/light-dark) · [MDN: color-scheme](https://developer.mozilla.org/en-US/docs/Web/CSS/color-scheme)
- [MDN: prefers-color-scheme](https://developer.mozilla.org/en-US/docs/Web/CSS/Reference/At-rules/@media/prefers-color-scheme) · [MDN: forced-colors](https://developer.mozilla.org/en-US/docs/Web/CSS/@media/forced-colors)
- [W3C/WAI: Focus Visible (SC 2.4.7)](https://www.w3.org/WAI/WCAG22/Understanding/focus-visible.html)
