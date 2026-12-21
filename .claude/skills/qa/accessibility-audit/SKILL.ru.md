---
name: accessibility-audit
description: "Проверьте страницу на соответствие WCAG 2.2 AA статическими проверками, ручным проходом с клавиатурой и масштабом и таблицей находок, которая отличает подтверждённые барьеры от догадок."
category: qa
tags: [accessibility, wcag, audit, qa, html, keyboard, focus, contrast]
models: [sonnet, opus, gpt-6, gemini-3, glm-5]
version: 1.0.0
created: 2026-12-21
updated: 2026-12-21
language: ru
original: accessibility-audit
author: ssrjkk
---

# Аудит доступности

> Автоматические проверки находят меньшинство реальных барьеров. Аудит — это статические проверки плюс проход с клавиатурой, масштабом и скринридером, где у каждой находки есть доказательство.

## Быстрый старт
1. Запустите статический линтер из раздела «Примеры» по HTML страницы; сначала почините язык, заголовок, ориентиры, заголовки, подписи и доступные имена.
2. Пройдите ручной чек-лист на каждой странице и состоянии: только клавиатура, масштаб 200 %, перекомпоновка на 320 px, скринридер, контраст реальных пар.
3. Запишите каждый барьер в таблицу находок с критерием, местом, доказательством и серьёзностью — и прямо скажите, что не проверялось.

## Когда использовать
- Перед релизом любой страницы, формы или компонента, которыми люди пользуются с клавиатуры, скринридера или увеличенного текста.
- Когда автоматический отчёт говорит «0 нарушений», а по странице ещё никто не прошёл клавишей Tab.
- Когда добавляете диалоги, меню, кастомные элементы управления, карусели, перетаскивание или вход в аккаунт (дополнения WCAG 2.2).
- Для контраста и пар токенов на уровне дизайна смотрите `design/dark-mode-tokens` и `design/ui-ux-system-pro`; для сквозных браузерных проверок — `qa/browser-automation`.

## Лучшие практики
- **Начинайте с нативной семантики.** `<button>` для действий, `<a href>` для навигации, настоящая `<table>` для таблиц и `<label for>` для полей. ARIA только закрывает пробелы: `div` с `role="button"` обязан быть фокусируемым, работать по Enter и Space и иметь имя.
- **Одна страница — один контур.** `<html lang>`, уникальный описательный `<title>`, один `<h1>`, заголовки по порядку без пропусков уровней, ориентиры (`header`, `nav`, `main`, `footer`) и ссылка пропуска к `#main` первым фокусируемым элементом.
- **У каждого элемента управления и изображения есть имя.** Смысловые изображения получают `alt`, декоративные и иконки — `alt=""` или `aria-hidden="true"`. Кнопки-иконки получают `aria-label`. Текст ссылки понятен вне контекста: никаких «нажмите здесь» и голых «подробнее».
- **Клавиатура — база.** Всё работает через Tab, Shift+Tab, Enter, Space, стрелки и Escape в логичном порядке; нет положительного `tabindex`; нет клавиатурной ловушки; фокус входит в диалог и возвращается на триггер; фокус всегда виден (≥ 3:1 к фону) и никогда не скрыт под липкими шапками.
- **Формы объясняют и прощают.** Постоянные подписи, подсказки через `aria-describedby`, `aria-invalid` с сообщением, как исправить, сводка ошибок, получающая фокус, токены `autocomplete`, чтобы страница не спрашивала дважды (3.3.7), и никаких когнитивных головоломок при входе (3.3.8).
- **Контраст на реальных парах.** 4.5:1 для основного текста, 3:1 для крупного текста (24 px или 18.66 px жирным), иконок, границ полей, линий графиков и колец фокуса — в каждом состоянии и в обеих темах. Проверяйте вычисленные цвета, а не палитру.
- **Размер цели и указатель.** Интерактивные цели не меньше 24 × 24 CSS px (2.5.8 AA) или разнесены так, чтобы круг 24 px не перекрывал соседний; 44 px — хороший ориентир комфорта. У каждого перетаскивания есть альтернатива одним указателем (2.5.7).
- **Время, движение и статус.** Автоматическое движение дольше 5 с можно поставить на паузу; ничто не мигает три раза в секунду; `prefers-reduced-motion` уважается; статусные сообщения и ошибки объявляются через `role="status"` или `role="alert"`.
- **Перекомпоновка и масштаб.** При масштабе 200 % и вьюпорте 320 CSS px страница работает без двумерной прокрутки (кроме таблиц и карт); переопределения интервалов текста из 1.4.12 не обрезают контент.
- **Отчитывайтесь честно.** Автоматические инструменты находят лишь часть проблем; чистый линтер — не соответствие. Помечайте каждую находку как подтверждённую (со шагами или селектором) или «нужна ручная проверка» и никогда не пишите «полностью доступно» или «соответствует WCAG» без полного аудита людьми.

## Зависимости
Современный браузер для ручных проходов (клавиатура, масштаб, скринридер или экранный диктор ОС: NVDA, VoiceOver, Orca). Статическому линтеру нужен Python 3.10+ и никаких пакетов.

## Примеры

Ручной проход и таблица находок, которую заполняют после статического линтера:

```text
Static checks catch only part of WCAG; run these by hand on every page and state:
1. Keyboard only: Tab through the page, activate every control, confirm visible focus and a way out of dialogs.
2. Zoom and reflow: 200 % zoom and 320 px width without horizontal scrolling; text spacing overrides (1.4.12).
3. Screen reader smoke: landmarks, headings, form labels and errors, live announcements.
4. Contrast of real pairs: text 4.5:1; large text, UI borders, icons and focus rings 3:1.
5. Motion and time: reduced motion, pause for auto-playing content, nothing flashes 3+ times per second.
Findings: criterion | page and state | selector or steps | evidence | severity | verified or needs manual check
```

Статический линтер: код выхода 1 перечисляет каждую проваленную проверку с номером строки; чистый результат всё равно требует ручного прохода.

```python
from html.parser import HTMLParser
from pathlib import Path
import sys


class PageAudit(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.problems: list[str] = []
        self._interactive: list[dict] = []
        self._labelled: set[str] = set()
        self._implicit_label = 0
        self.headings: list[tuple[int, int]] = []
        self.title = False
        self.has_lang = False
        self.has_skip = False

    def _flag(self, line: int, code: str, message: str) -> None:
        self.problems.append(f"{line}: {code} {message}")

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        a = {name: (value or "") for name, value in attrs}
        line = self.getpos()[0]
        if tag == "html":
            self.has_lang = bool(a.get("lang", "").strip())
        elif tag == "title":
            self.title = True
        elif tag == "label":
            if a.get("for"):
                self._labelled.add(a["for"])
            else:
                self._implicit_label += 1
        elif tag == "img":
            if "alt" not in a:
                self._flag(line, "img-alt", "img needs alt (empty alt for decorative images)")
            elif a["alt"].strip() and self._interactive:
                self._interactive[-1]["named"] = True
        elif tag == "a" and a.get("href") == "#main":
            self.has_skip = True
        elif tag == "input":
            kind = a.get("type", "text").lower()
            if kind not in ("hidden", "submit", "button", "reset", "image"):
                named = (a.get("aria-label", "").strip() or a.get("aria-labelledby", "").strip()
                         or (a.get("id") and a["id"] in self._labelled) or self._implicit_label > 0)
                if not named:
                    self._flag(line, "input-label", f"input {a.get('id') or a.get('name') or '?'} has no label")
        elif tag in ("a", "button") and (tag == "button" or "href" in a):
            named = bool(a.get("aria-label", "").strip() or a.get("aria-labelledby", "").strip())
            self._interactive.append({"tag": tag, "line": line, "named": named, "text": []})
        if len(tag) == 2 and tag[0] == "h" and "1" <= tag[1] <= "6":
            self.headings.append((int(tag[1]), line))
        if "tabindex" in a and a["tabindex"].lstrip("+").isdigit() and int(a["tabindex"]) > 0:
            self._flag(line, "tabindex", "positive tabindex breaks the natural focus order")

    def handle_data(self, data: str) -> None:
        if self._interactive:
            self._interactive[-1]["text"].append(data)

    def handle_endtag(self, tag: str) -> None:
        if tag == "label" and self._implicit_label:
            self._implicit_label -= 1
        if tag in ("a", "button") and self._interactive and self._interactive[-1]["tag"] == tag:
            item = self._interactive.pop()
            if not item["named"] and not "".join(item["text"]).strip():
                self._flag(item["line"], "name", f"<{tag}> has no accessible name")


def audit(html: str) -> list[str]:
    page = PageAudit()
    page.feed(html)
    page.close()
    problems = list(page.problems)
    if not page.has_lang:
        problems.insert(0, "1: html-lang <html> needs a lang attribute")
    if not page.title:
        problems.insert(0, "1: title <title> is missing")
    levels = [level for level, _line in page.headings]
    if levels.count(1) != 1:
        problems.append(f"1: h1 expected exactly one <h1>, found {levels.count(1)}")
    elif levels and levels[0] != 1:
        problems.append(f"{page.headings[0][1]}: h1 the first heading must be <h1>")
    for (previous, _), (level, line) in zip(page.headings, page.headings[1:]):
        if level > previous + 1:
            problems.append(f"{line}: heading-skip h{previous} to h{level}")
    if not page.has_skip:
        problems.append('1: skip-link add <a href="#main"> as the first focusable element')
    return problems


if __name__ == "__main__":
    source = Path(sys.argv[1]).read_text(encoding="utf-8")
    issues = audit(source)
    print("\n".join(issues) if issues else "Static audit OK; manual keyboard, zoom and screen-reader passes still required")
    raise SystemExit(1 if issues else 0)
```

Проходящий образец: сохраните как `index.html`. В нём есть ориентиры, ссылка пропуска, поля с подписями и токенами автозаполнения, таблица с заголовком, кнопка-иконка с именем, декоративные изображения, скрытые от вспомогательных технологий, и видимые стили фокуса.

```html
<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Library account: accessibility specimen</title>
<style>
  *, *::before, *::after { box-sizing: border-box; }
  body { margin: 0; font: 1rem/1.55 system-ui, sans-serif; color: #16202c; background: #f5f7fa; }
  a { color: #1742b5; }
  .skip { position: absolute; inset-inline-start: -999px; top: 0; padding: .5rem .75rem; background: #fff; }
  .skip:focus { inset-inline-start: .5rem; top: .5rem; z-index: 10; }
  header, nav, main, footer { max-inline-size: 44rem; margin-inline: auto; padding: .75rem 1rem; }
  nav ul { display: flex; flex-wrap: wrap; gap: .5rem 1.25rem; list-style: none; margin: 0; padding: 0; }
  nav a, footer a { display: inline-flex; align-items: center; min-block-size: 44px; }
  h1 { font-size: 1.6rem; line-height: 1.2; }
  label { display: block; font-weight: 600; margin-block: .75rem .25rem; }
  .hint { margin: 0 0 .25rem; color: #44526a; font-size: .925rem; }
  input[type="email"] { inline-size: 100%; min-block-size: 44px; padding: .5rem .65rem; font: inherit; border: 1px solid #5d6b82; border-radius: .5rem; }
  .check { display: flex; align-items: center; gap: .5rem; font-weight: 400; }
  .check input { inline-size: 1.25rem; block-size: 1.25rem; }
  button { min-block-size: 44px; min-inline-size: 44px; padding: .35rem .8rem; font: inherit; border-radius: .5rem; border: 1px solid #1b4fd8; background: #1b4fd8; color: #fff; cursor: pointer; }
  :focus-visible { outline: 3px solid #1646a0; outline-offset: 2px; }
  table { border-collapse: collapse; inline-size: 100%; }
  caption { text-align: start; font-weight: 600; padding-block: .5rem; }
  th, td { padding: .45rem .6rem; border-block-end: 1px solid #77839a; text-align: start; }
  .muted { color: #44526a; font-size: .925rem; }
</style>
</head>
<body>
<a class="skip" href="#main">Skip to main content</a>
<header>
  <p><strong>North Pier Library</strong></p>
</header>
<nav aria-label="Primary">
  <ul>
    <li><a href="#account">Account</a></li>
    <li><a href="#loans">Current loans</a></li>
  </ul>
</nav>
<main id="main" tabindex="-1">
  <h1>Your library account</h1>
  <p>Signed in as <strong>Ada Lovelace</strong> <img src="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='48' height='24'%3E%3Crect width='48' height='24' rx='4' fill='%231b4fd8'/%3E%3C/svg%3E" alt="Gold member" width="48" height="24"></p>

  <section id="account" aria-labelledby="account-title">
    <h2 id="account-title">Reminder email</h2>
    <form novalidate>
      <label for="email">Reminder email</label>
      <p class="hint" id="email_hint">We send due-date reminders here. We never share it.</p>
      <input id="email" name="email" type="email" autocomplete="email" inputmode="email" aria-describedby="email_hint" value="ada@example.org">
      <label class="check"><input type="checkbox" id="digest" name="digest" checked> Include the monthly new-arrivals digest</label>
      <p><button type="submit">Save reminder settings</button></p>
    </form>
  </section>

  <section id="loans" aria-labelledby="loans-title">
    <h2 id="loans-title">Current loans</h2>
    <table>
      <caption>Loans due in December 2026</caption>
      <thead>
        <tr><th scope="col">Title</th><th scope="col">Due</th><th scope="col">Action</th></tr>
      </thead>
      <tbody>
        <tr><th scope="row">The Quiet Channel</th><td>24 Dec 2026</td><td><button type="button" aria-label="Renew The Quiet Channel">Renew</button></td></tr>
        <tr><th scope="row">Field Notes on Tides</th><td>02 Jan 2027</td><td><button type="button" aria-label="Renew Field Notes on Tides">Renew</button></td></tr>
      </tbody>
    </table>
    <p class="muted">Data is example content. <span aria-hidden="true">★</span> marks staff picks.</p>
  </section>
</main>
<footer>
  <p><a href="#account">Contact the library desk</a> · <a href="#main">Back to content</a></p>
</footer>
</body>
</html>
```

Что добавила WCAG 2.2, чего нет в старых чек-листах:

```text
New in WCAG 2.2 (AA unless noted):
2.4.11 Focus Not Obscured (Minimum): the focused control is not hidden by sticky headers or banners.
2.5.7 Dragging Movements: every drag action has a single-pointer alternative (buttons, inputs).
2.5.8 Target Size (Minimum): pointer targets at least 24x24 CSS px or spaced so a 24 px circle does not overlap another.
3.2.6 Consistent Help: help mechanisms (contact, chat, phone) stay in the same relative place across pages.
3.3.7 Redundant Entry: do not ask for the same information twice in one process; offer autofill or carry it over.
3.3.8 Accessible Authentication (Minimum): no cognitive test to sign in; allow paste and password managers.
```

## По шагам
1. Зафиксируйте объём: список страниц, состояний, вьюпортов и языков и цель WCAG 2.2 AA.
2. Прогоните статический линтер по каждой странице; почините структуру, имена, подписи и заголовки до ручного тестирования.
3. Пройдите только клавиатурой: сначала ссылка пропуска, затем логичный порядок Tab, видимый фокус, активация Enter/Space, Escape и возврат фокуса для диалогов.
4. Увеличьте масштаб до 200 % и поставьте вьюпорт 320 px; проверьте перекомпоновку, переопределения интервалов текста и отсутствие обрезанного или скрытого контента.
5. Сделайте дымовой проход скринридером: ориентиры, заголовки, подписи и ошибки форм, объявления статусов, изображения.
6. Измерьте контраст вычисленных цветов для текста, границ, иконок и колец фокуса в каждом состоянии; проверьте reduced motion и тайминги.
7. Заполните таблицу находок, оцените серьёзность, отметьте каждую как подтверждённую или «нужна ручная проверка» и явно напишите, какие проходы не выполнялись.

## Валидация
- Линтер завершается с кодом 0 на образце и с кодом 1, называя строку, при отсутствии `lang`, `alt`, подписи у поля, имени у кнопки или ссылки, втором `<h1>`, пропуске уровня заголовка, положительном `tabindex` или отсутствии ссылки пропуска.
- Проход только клавиатурой достигает каждого элемента управления в визуальном порядке, показывает видимое кольцо фокуса и позволяет выйти из любого диалога или меню.
- На 320 px и при масштабе 200 % страница прокручивается в одном измерении, а текст остаётся читаемым при изменённых интервалах.
- Каждая находка в таблице называет критерий WCAG 2.2, место, доказательство и статус проверки; отчёт говорит, что не тестировалось.
- Это статический линтер и ручной чек-лист, а не сертификация; соответствие требует полного аудита с участием пользователей вспомогательных технологий.

## Решение проблем
- Линтер ругается на поле, которое выглядит подписанным: `<label>` должен идти до поля с совпадающими `for`/`id`, либо полю нужен `aria-label`/`aria-labelledby`.
- Кастомный выпадающий список недоступен с клавиатуры: замените его на `<select>` или добавьте `tabindex="0"`, обработку Enter/Space/стрелок, `aria-expanded` и управление фокусом.
- Кольцо фокуса теряется на тёмной шапке: стилизуйте `:focus-visible` кольцом с контрастом 3:1 на каждой поверхности или двухцветным контуром.
- Ссылка пропуска не переводит фокус: укажите её на контейнер с `tabindex="-1"` (`<main id="main" tabindex="-1">`).
- Масштаб ломает раскладку: замените фиксированные высоты и пиксельные ширины текстовых контейнеров на `min-height`, `max-inline-size` и переносы.
- Скринридер читает иконку как «звезда» или «изображение»: добавьте декоративным иконкам `alt=""` или `aria-hidden="true"` и проверьте доступное имя кнопок-иконок.

## Первоисточники
- [W3C/WAI: WCAG 2.2 Understanding documents](https://www.w3.org/WAI/WCAG22/Understanding/) · [Non-text Content (1.1.1)](https://www.w3.org/WAI/WCAG22/Understanding/non-text-content.html) · [Info and Relationships (1.3.1)](https://www.w3.org/WAI/WCAG22/Understanding/info-and-relationships.html)
- [Keyboard (2.1.1)](https://www.w3.org/WAI/WCAG22/Understanding/keyboard.html) · [No Keyboard Trap (2.1.2)](https://www.w3.org/WAI/WCAG22/Understanding/no-keyboard-trap.html) · [Bypass Blocks (2.4.1)](https://www.w3.org/WAI/WCAG22/Understanding/bypass-blocks.html) · [Focus Visible (2.4.7)](https://www.w3.org/WAI/WCAG22/Understanding/focus-visible.html)
- [Focus Not Obscured (2.4.11)](https://www.w3.org/WAI/WCAG22/Understanding/focus-not-obscured-minimum.html) · [Dragging Movements (2.5.7)](https://www.w3.org/WAI/WCAG22/Understanding/dragging-movements.html) · [Target Size (2.5.8)](https://www.w3.org/WAI/WCAG22/Understanding/target-size-minimum.html)
- [Consistent Help (3.2.6)](https://www.w3.org/WAI/WCAG22/Understanding/consistent-help.html) · [Redundant Entry (3.3.7)](https://www.w3.org/WAI/WCAG22/Understanding/redundant-entry.html) · [Accessible Authentication (3.3.8)](https://www.w3.org/WAI/WCAG22/Understanding/accessible-authentication-minimum.html)
- [Name, Role, Value (4.1.2)](https://www.w3.org/WAI/WCAG22/Understanding/name-role-value.html) · [Status Messages (4.1.3)](https://www.w3.org/WAI/WCAG22/Understanding/status-messages.html) · [MDN: ARIA](https://developer.mozilla.org/en-US/docs/Web/Accessibility/ARIA)
