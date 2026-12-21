---
name: interface-motion
description: "Проектируйте движение интерфейса осмысленно: токены длительности и easing, transform-origin, прерываемые переходы и путь для reduced motion."
category: design
tags: [motion, animation, design, css, micro-interactions, accessibility, frontend]
models: [sonnet, opus, gpt-6, gemini-3, glm-5]
version: 1.0.0
created: 2026-12-21
updated: 2026-12-21
language: ru
original: interface-motion
author: ssrjkk
---

# Движение интерфейса

> Анимация — не украшение. Она объясняет, что изменилось, откуда пришло и куда ушло, — быстрее четверти секунды.

## Быстрый старт
1. Назовите, что объясняет каждая анимация (смена состояния, происхождение, непрерывность), и удалите те, у которых ответа нет.
2. Выберите длительность и easing из таблицы токенов в разделе «Примеры», запустите аудит и вставьте напечатанные свойства `--motion-*` в `motion.css`.
3. Проверьте образец на обычной скорости, в замедлении и с включённым reduced motion; прервите каждый переход на полпути.

## Когда использовать
- Когда hover, нажатие, открытие и закрытие ощущаются либо мгновенными и резкими, либо медленными и «резиновыми».
- Когда элемент выпрыгивает не из того угла, перезапускается с нуля при каждом клике или игнорирует `prefers-reduced-motion`.
- Когда добавляете в веб-интерфейс меню, поповеры, переключатели, вкладки, панели или перестановку списка.
- Для визуального направления за движением смотрите `design/design-taste-direction`; для полноценных лонч-фильмов и кинетической типографики — `media/cinetic-studio`.

## Лучшие практики
- **Объясняйте изменение.** Входящие элементы приходят с той стороны, откуда логично появляются; уходящие уходят быстрее, чем приходили. Статическая иерархия первична: если убрать движение и интерфейс остаётся понятным, движение было декором.
- **Длительности из маленькой шкалы.** Отклик нажатия и hover: 60–150 мс. Уход: 100–300 мс. Вход и перемещение: 150–400 мс. Расстояние и размер увеличивают число; уход остаётся короче входа, чтобы интерфейс ощущался отзывчивым, а не сонным.
- **Easing по направлению.** Вход замедляется (`cubic-bezier(0.2, 0.8, 0.2, 1)`), уход ускоряется (`cubic-bezier(0.4, 0, 1, 1)`), элементы, едущие через экран, плавны на обоих концах (`cubic-bezier(0.4, 0, 0.2, 1)`). Linear — только для непрерывных циклов: спиннеров, прогресса, бегущей строки. Никаких отскоков и перелётов у функциональных элементов управления.
- **Привязывайте origin.** Ставьте `transform-origin` туда, откуда начинается изменение, — кнопка, точка клика, раскрывшаяся строка, — а не масштабируйте каждый поповер из центра экрана.
- **Делайте переход прерываемым.** Переход должен разворачиваться из текущей позиции, если пользователь кликнул ещё раз на полпути. CSS-переходы на тех же свойствах делают это бесплатно; управляемые скриптом keyframes должны читать текущее значение или использовать `getAnimations()`, чтобы элемент продолжал с того места, где он сейчас. Никогда не блокируйте триггер и не перехватывайте события указателя, пока идёт анимация.
- **Предпочитайте свойства композитора.** Анимируйте `transform` и `opacity`; вместе с `transition-behavior: allow-discrete` и `@starting-style` анимируйте появление и исчезновение поповеров и диалогов из `display`. Не анимируйте `width`, `height`, `top` и `left` в обычных переходах интерфейса.
- **Reduced motion — полноценный путь.** В `@media (prefers-reduced-motion: reduce)` уберите масштаб, сдвиг, параллакс и зацикленное движение; оставьте мгновенную или короткую (≤ 100 мс) смену прозрачности, чтобы изменение состояния всё равно считывалось.
- **Hover доступен не всем.** Стили `:hover` держите внутри `@media (hover: hover)`, всегда оставляйте видимое кольцо `:focus-visible`, а пользователям касания давайте ту же информацию через `:active` и постоянное состояние.
- **Сначала действие, потом анимация.** Запускайте действие по первому клику; движение сопровождает смену состояния, а не задерживает её. Пользователь, кликнувший трижды подряд, должен получить три подтверждения, а не очередь.

## Зависимости
Для образца нужен современный браузер с поддержкой popover, `@starting-style` и `allow-discrete`. Аудиту нужен Python 3.10+ и никаких пакетов.

## Примеры

Таблица токенов движения, сохранённая как `motion_tokens.txt`:

```text
# name = duration | easing | role
press = 110ms | cubic-bezier(0.2, 0.8, 0.2, 1) | feedback
exit = 150ms | cubic-bezier(0.4, 0, 1, 1) | exit
enter = 220ms | cubic-bezier(0.2, 0.8, 0.2, 1) | enter
move = 280ms | cubic-bezier(0.4, 0, 0.2, 1) | move
```

Аудит печатает CSS-объявления и отклоняет длительности вне диапазона роли, linear на смене состояния, некорректные кривые Безье и уход медленнее входа:

```python
from pathlib import Path
import re
import sys

RANGES = {"feedback": (60, 150), "exit": (100, 300), "enter": (150, 400), "move": (150, 400)}
BEZIER = re.compile(r"cubic-bezier\(([^)]+)\)")


def parse(text: str) -> dict[str, tuple[int, str, str]]:
    tokens: dict[str, tuple[int, str, str]] = {}
    for line in text.splitlines():
        if "=" not in line or line.lstrip().startswith("#"):
            continue
        name, rest = (part.strip() for part in line.split("=", 1))
        duration, easing, role = (part.strip() for part in rest.split("|"))
        tokens[name] = (int(duration.removesuffix("ms")), easing, role)
    return tokens


def audit(tokens: dict[str, tuple[int, str, str]]) -> list[str]:
    problems: list[str] = []
    for name, (ms, easing, role) in tokens.items():
        low, high = RANGES.get(role, (0, 10_000))
        if not low <= ms <= high:
            problems.append(f"{name}: {ms}ms outside {low}-{high}ms for {role}")
        if easing == "linear":
            problems.append(f"{name}: linear easing blurs a state change; keep it for continuous loops only")
            continue
        match = BEZIER.fullmatch(easing)
        points = [float(value) for value in match[1].split(",")] if match else []
        if len(points) != 4 or not all(0.0 <= value <= 1.0 for value in points):
            problems.append(f"{name}: cubic-bezier needs four values in 0..1, got {easing}")
    if "exit" in tokens and "enter" in tokens and tokens["exit"][0] > tokens["enter"][0]:
        problems.append("exit: slower than enter; an exit should leave faster than an entrance arrives")
    return problems


if __name__ == "__main__":
    tokens = parse(Path(sys.argv[1]).read_text(encoding="utf-8"))
    for name, (ms, easing, _role) in tokens.items():
        print(f"--motion-{name}: {ms}ms {easing};")
    problems = audit(tokens)
    print("\n".join(problems) if problems else "Motion tokens OK")
    raise SystemExit(1 if problems else 0)
```

`motion.css`: свойства `--motion-*` — вывод аудита; правила ниже показывают отклик на нажатие, поповер с якорем у колокольчика, прерываемые переходы и путь для reduced motion.

```css
:root {
  /* Motion tokens: printed by motion_audit.py from motion_tokens.txt. */
  --motion-press: 110ms cubic-bezier(0.2, 0.8, 0.2, 1);
  --motion-exit: 150ms cubic-bezier(0.4, 0, 1, 1);
  --motion-enter: 220ms cubic-bezier(0.2, 0.8, 0.2, 1);
  --motion-move: 280ms cubic-bezier(0.4, 0, 0.2, 1);
}
*, *::before, *::after { box-sizing: border-box; }
body { margin: 0; padding: 1rem; font: 1rem/1.5 system-ui, sans-serif; color: #16202c; background: #f5f7fa; }
main { max-inline-size: 36rem; margin-inline: auto; min-block-size: 22rem; }
h1 { font-size: 1.5rem; line-height: 1.25; }
button { min-block-size: 44px; font: inherit; }
#bell {
  padding: .5rem 1rem; border-radius: .6rem; border: 1px solid #1b4fd8; background: #1b4fd8; color: #fff; cursor: pointer;
  transition: transform var(--motion-press), background-color var(--motion-move);
}
@media (hover: hover) { #bell:hover { background: #1742b5; } }
#bell:active { transform: scale(.97); }
#bell:focus-visible { outline: 3px solid #1b4fd8; outline-offset: 2px; }
.dot { display: inline-block; inline-size: .5rem; block-size: .5rem; margin-inline-start: .4rem; border-radius: 50%; background: #ffd166; vertical-align: middle; transition: scale var(--motion-move); }
#bell[aria-expanded="true"] .dot { scale: 1.7; }

.widget { position: relative; display: inline-block; }
.panel {
  position: absolute; z-index: 1; inset-block-start: calc(100% + .5rem); inset-inline-start: 0;
  margin: 0; padding: 1rem; inline-size: min(22rem, calc(100vw - 2rem));
  border: 1px solid #77839a; border-radius: .75rem; background: #fff; color: inherit;
  box-shadow: 0 12px 32px rgb(22 32 44 / .18);
  transform-origin: 1.5rem 0; /* grows out of the bell, not out of the viewport centre */
  display: none; opacity: 0; transform: translateY(-8px) scale(.96);
  transition: opacity var(--motion-enter), transform var(--motion-enter), display var(--motion-enter) allow-discrete;
}
.panel[data-open] { display: block; opacity: 1; transform: none; }
@starting-style { .panel[data-open] { opacity: 0; transform: translateY(-8px) scale(.96); } }
.panel:not([data-open]) {
  transition: opacity var(--motion-exit), transform var(--motion-exit), display var(--motion-exit) allow-discrete;
}
.panel h2 { font-size: 1.05rem; margin: 0 0 .35rem; }
.panel ul { margin: 0; padding-inline-start: 1.2rem; }

@media (prefers-reduced-motion: reduce) {
  :root { --motion-press: 1ms linear; --motion-enter: 80ms linear; --motion-exit: 60ms linear; --motion-move: 1ms linear; }
  #bell:active { transform: none; }
  .panel, .panel[data-open], .dot, #bell[aria-expanded="true"] .dot { transform: none; scale: 1; }
  @starting-style { .panel[data-open] { transform: none; } }
}
```

`index.html`: нажмите на колокольчик, затем нажмите ещё раз, пока панель ещё движется, — переход развернётся из текущей позиции, а не скачком.

```html
<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Interface motion: specimen</title>
<link rel="stylesheet" href="motion.css">
</head>
<body>
<main>
  <h1>Notifications</h1>
  <p>Click the bell, then click it again mid-animation: the panel reverses from where it is instead of snapping.</p>
  <div class="widget">
    <button type="button" id="bell" aria-expanded="false" aria-controls="panel">Bell <span class="dot" aria-hidden="true"></span></button>

    <div id="panel" class="panel" role="region" aria-label="Notifications">
      <h2>3 new alerts</h2>
      <ul>
        <li>Saved search "Invoices Q3" matched 4 new items.</li>
        <li>Weekly digest is ready.</li>
        <li>Export finished.</li>
      </ul>
    </div>
  </div>
  <p id="status" role="status"></p>
</main>
<script>
  const bell = document.querySelector("#bell");
  const panel = document.querySelector("#panel");
  const status = document.querySelector("#status");

  bell.addEventListener("click", () => {
    const open = !panel.hasAttribute("data-open");
    panel.toggleAttribute("data-open", open);
    bell.setAttribute("aria-expanded", String(open));
    status.textContent = open ? "Notifications opened." : "Notifications closed.";
  });
</script>
</body>
</html>
```

## По шагам
1. Перечислите все анимации интерфейса и напишите по одному предложению, что каждая объясняет; остальное удалите.
2. Заполните `motion_tokens.txt` и запустите `motion_audit.py`; исправьте все проблемы до написания CSS компонентов.
3. Вставьте напечатанные свойства `--motion-*` в таблицу стилей и используйте их по роли, а не случайные значения в мс.
4. Привяжите трансформации через `transform-origin`; отклик на нажатие держите на `:active`, hover — внутри `@media (hover: hover)`, а focus-visible — всегда видимым.
5. Соберите открытие и закрытие как переходы `transform` и `opacity` с `allow-discrete` и `@starting-style`; убедитесь, что второй клик на полпути плавно разворачивает движение.
6. Добавьте блок `prefers-reduced-motion: reduce` и убедитесь, что смена состояния читается без transform и scale.
7. Запишите короткий клип на обычной скорости и в замедлении, посчитайте пропущенные кадры при подёргиваниях и проверьте на среднем телефоне.

## Валидация
- `motion_audit.py` печатает четыре объявления `--motion-*` и `Motion tokens OK`, а также ловит длительность вне диапазона роли, `linear` на смене состояния, некорректную кривую или уход медленнее входа.
- Таблица стилей содержит ровно напечатанные объявления токенов и использует их через `var(--motion-*)`; сырых значений в миллисекундах в правилах переходов вне блока reduced motion не осталось.
- В образце два быстрых клика по колокольчику оставляют панель закрытой с `aria-expanded="false"` и без скачка; панель растёт из `transform-origin: 1.5rem 0` рядом с колокольчиком, а не из центра экрана.
- При эмуляции reduced motion `transform` равен `none`, длительности не больше 100 мс, а открытое состояние по-прежнему видно и объявлено.
- Это браузерный образец и аудит токенов, а не покадровый профиль производительности и не заявление о соответствии WCAG.

## Решение проблем
- Панель скачет в начало при клике на полпути: скрипт перезапускает keyframes с нуля; ведите изменение CSS-переходом к целевому состоянию или продолжайте с `getAnimations()`.
- Открытие плавное, а закрытие замирает: добавьте `transition-behavior: allow-discrete` для `overlay` и `display` и дайте закрытому состоянию собственный переход ухода.
- Панель масштабируется из собственного центра или приземляется вдали от триггера: задайте `transform-origin` в точке якоря и позиционируйте её относительно обёртки с `position: relative` (`inset-block-start: calc(100% + .5rem)`, `inset-inline-start: 0`).
- Анимации кажутся вялыми: снизьте длительности до диапазонов выше, укоротите уход и уберите анимации, которые не объясняют изменение.
- Пользователи жалуются на головокружение: блок reduced motion отключает трансформации и циклы, но оставляет короткое затухание; проверьте системной настройкой и эмуляцией в браузере.
- Отклик на нажатие виден только с мышью: убедитесь, что стили `:active` и `:focus-visible` есть вне `@media (hover: hover)`.

## Первоисточники
- [MDN: transition](https://developer.mozilla.org/en-US/docs/Web/CSS/transition) · [transition-behavior](https://developer.mozilla.org/en-US/docs/Web/CSS/transition-behavior) · [@starting-style](https://developer.mozilla.org/en-US/docs/Web/CSS/@starting-style)
- [MDN: transform-origin](https://developer.mozilla.org/en-US/docs/Web/CSS/transform-origin) · [prefers-reduced-motion](https://developer.mozilla.org/en-US/docs/Web/CSS/Reference/At-rules/@media/prefers-reduced-motion)
- [MDN: Popover API](https://developer.mozilla.org/en-US/docs/Web/API/Popover_API) · [Element.getAnimations()](https://developer.mozilla.org/en-US/docs/Web/API/Element/getAnimations)
- [W3C/WAI: Animation from Interactions (SC 2.3.3)](https://www.w3.org/WAI/WCAG22/Understanding/animation-from-interactions.html) · [Pause, Stop, Hide (SC 2.2.2)](https://www.w3.org/WAI/WCAG22/Understanding/pause-stop-hide.html)
