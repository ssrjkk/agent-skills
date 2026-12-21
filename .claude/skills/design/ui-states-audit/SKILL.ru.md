---
name: ui-states-audit
description: "Проверьте UI-область с данными на пропущенные состояния загрузки, пустоты, ошибки, офлайна и длинного списка и сдайте матрицу состояний с запускаемым образцом."
category: design
tags: [ui-states, design, ux, loading, empty-state, error-handling, accessibility, frontend]
models: [sonnet, opus, gpt-6, gemini-3, glm-5]
version: 1.0.0
created: 2026-12-21
updated: 2026-12-21
language: ru
original: ui-states-audit
author: ssrjkk
---

# Аудит состояний интерфейса

> Агенты делают счастливый путь и на этом останавливаются. А пользователи живут в недостающих состояниях.

## Быстрый старт
1. Возьмите одну область с данными (список, карточку, панель) и перечислите все состояния, в которых она может находиться, до написания разметки.
2. Для каждого состояния отметьте, где пользователь его видит или слышит: заголовок, текст, кнопка, live-регион. Пустое значение означает «пропущено».
3. Сохраните заполненную матрицу как `states.txt` и запустите проверку из раздела «Примеры»; исправьте все строки `missing:`, затем соберите образец.

## Когда использовать
- Когда экран показывает только успех, а все уверены, что загрузку, пустоту и ошибки «добавим потом».
- Когда на ревью находится «Что-то пошло не так», бесконечный спиннер или «Нет данных» в ответ на упавший запрос.
- Когда добавляете список, дашборд, результаты поиска, входящие или любую область, которая асинхронно получает данные.
- Не для статичных маркетинговых страниц без данных (`design/landing-page-pro`) и не для визуальной полировки, не связанной с логикой состояний (`design/ui-polish-audit`).

## Лучшие практики
- **Разделяйте загрузку и обновление.** Первая загрузка может показать скелетон с `aria-busy="true"`; обновление оставляет старый контент на месте и сообщает о прогрессе, а не очищает экран.
- **Делите пустоту на три состояния.** Первый вход (что это и главное действие), очищено (подтверждение удаления и Undo) и нет результатов (повторите активный запрос и предложите «Сбросить фильтры»). Ошибка — это никогда не пустое состояние.
- **Ошибку показывайте внутри сломавшейся области.** Скажите, что не получилось и что делать дальше, сохраните введённое или выбранное пользователем и предложите «Повторить». Добавьте тайм-аут, чтобы ожидающий запрос всегда заканчивался повторяемой ошибкой, а не бесконечным спиннером.
- **Честно показывайте частичные и устаревшие данные.** Скажите, чего не хватает («Показано 20 из 214»), когда данные обновлялись последний раз и какие действия недоступны офлайн. Не выдавайте кэш за свежие данные молча.
- **Планируйте длинный контент.** Пагинация или «Показать ещё» с общим количеством, стабильная высота строки и явный маркер конца. Тысяча строк не должна выталкивать подвал за пределы досягаемости.
- **Подтверждайте успех там, где было действие.** Короткое сообщение `role="status"` рядом с элементом управления, а не только тост в углу.
- **Держите раскладку стабильной.** Зарезервируйте минимальную высоту области, чтобы страница не прыгала между скелетоном, пустотой и ошибкой; элементы управления — не ниже 44 px и доступны с клавиатуры.
- **Объявляйте сдержанно.** `role="status"` — для вежливых обновлений, `role="alert"` — только для ошибок, требующих немедленного внимания; ставьте `aria-busy` на область во время загрузки и никогда не переводите фокус при фоновом обновлении.

## Зависимости
Для образца нужен современный браузер. Проверке нужен Python 3.10+ и никаких пакетов.

## Примеры

Матрица для панели сохранённых поисков, сохранённая как `states.txt` (по одной строке на состояние):

```text
loading = skeleton rows, aria-busy on the panel, status "Loading saved searches"
refreshing = previous rows stay visible, status "Refreshing", controls remain usable
empty_first_use = "No saved searches yet" + Save current search
empty_cleared = "Saved search deleted" + Undo
no_results = active query in the heading + Clear filters
error = inline alert with reason + Retry, filters kept
offline = banner "You are offline" + cached data marked as local
partial = "Showing 20 of 214" + what is missing + Retry
success = status "Saved Invoices Q3" next to the save button
long_content = page size 20 + "Show 20 more (214 total)" + end marker
```

Гейт состояний: код выхода 1 перечисляет каждое состояние, у которого нет видимого или объявленного ответа.

```python
from pathlib import Path
import sys

REQUIRED = (
    "loading", "refreshing", "empty_first_use", "empty_cleared", "no_results",
    "error", "offline", "partial", "success", "long_content",
)


def parse_matrix(text: str) -> dict[str, str]:
    covered: dict[str, str] = {}
    for line in text.splitlines():
        if "=" in line and not line.lstrip().startswith("#"):
            key, value = line.split("=", 1)
            covered[key.strip()] = value.strip()
    return covered


def missing_states(covered: dict[str, str]) -> list[str]:
    return [state for state in REQUIRED if not covered.get(state, "").strip()]


if __name__ == "__main__":
    covered = parse_matrix(Path(sys.argv[1]).read_text(encoding="utf-8"))
    missing = missing_states(covered)
    print("\n".join(f"missing: {state}" for state in missing) if missing else "All states covered")
    raise SystemExit(1 if missing else 0)
```

Вопросы, которые задают про каждое состояние матрицы:

```text
1. What happened?            (plain words, no raw error codes)
2. What can I do now?        (one primary action: retry, clear filters, save, undo)
3. What happens next?        (loading ends in data or a retryable error, never in a spinner forever)
Never: "No data" for a failure, a toast as the only error, a disabled whole page while one region loads.
```

Запускаемый образец: сохраните как `index.html` и переключайте состояния радиогруппой, проверяя сообщения, объявления и стабильность раскладки на 320 px и на десктопной ширине.

```html
<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Saved searches: state specimen</title>
<style>
  *, *::before, *::after { box-sizing: border-box; }
  body { margin: 0; font: 1rem/1.5 system-ui, sans-serif; color: #16202c; background: #f5f7fa; }
  main { max-inline-size: 42rem; margin-inline: auto; padding: 1rem; }
  [hidden] { display: none !important; }
  fieldset { border: 1px solid #77839a; border-radius: .5rem; padding: .75rem; margin: 0 0 1rem; }
  legend { font-weight: 600; padding-inline: .25rem; }
  .switcher { display: flex; flex-wrap: wrap; gap: .25rem 1rem; }
  .switcher label { display: inline-flex; align-items: center; gap: .35rem; min-block-size: 44px; cursor: pointer; }
  #panel { min-block-size: 21rem; background: #fff; border: 1px solid #77839a; border-radius: .75rem; padding: 1rem; }
  h1 { font-size: 1.6rem; line-height: 1.2; }
  h2 { font-size: 1.15rem; line-height: 1.3; margin-block: 0 0.5rem; }
  button, a { font: inherit; }
  button { min-block-size: 44px; padding: .4rem 1rem; border-radius: .5rem; border: 1px solid #1b4fd8; background: #1b4fd8; color: #fff; cursor: pointer; }
  button.secondary { background: #fff; color: #1b4fd8; }
  button:focus-visible, a:focus-visible, input:focus-visible { outline: 3px solid #1b4fd8; outline-offset: 2px; }
  #status { min-block-size: 1.5rem; margin: 0 0 .5rem; color: #3d4a5c; }
  .skeleton { block-size: 1rem; border-radius: .25rem; background: #d9e0ea; margin-block: .6rem; }
  .alert { border-inline-start: .35rem solid #b42318; background: #fdf1ef; padding: .75rem; border-radius: .25rem; }
  .banner { background: #fff4d6; border: 1px solid #8a4b00; padding: .5rem .75rem; border-radius: .25rem; }
  ol { margin-block: .5rem; padding-inline-start: 1.25rem; }
  li { padding-block: .2rem; }
</style>
</head>
<body>
<main>
  <h1>Saved searches</h1>
  <fieldset class="switcher">
    <legend>Preview a state</legend>
    <label><input type="radio" name="state" value="loading" checked> Loading</label>
    <label><input type="radio" name="state" value="refreshing"> Refreshing</label>
    <label><input type="radio" name="state" value="empty_first_use"> First use</label>
    <label><input type="radio" name="state" value="empty_cleared"> Cleared</label>
    <label><input type="radio" name="state" value="no_results"> No results</label>
    <label><input type="radio" name="state" value="error"> Error</label>
    <label><input type="radio" name="state" value="offline"> Offline</label>
    <label><input type="radio" name="state" value="partial"> Partial</label>
    <label><input type="radio" name="state" value="success"> Saved</label>
    <label><input type="radio" name="state" value="long_content"> Long list</label>
  </fieldset>

  <section id="panel" aria-labelledby="panel-title" aria-busy="true">
    <h2 id="panel-title">Saved searches</h2>
    <p id="status" role="status"></p>

    <div data-state="loading">
      <div class="skeleton" aria-hidden="true"></div>
      <div class="skeleton" aria-hidden="true" style="inline-size: 80%"></div>
      <div class="skeleton" aria-hidden="true" style="inline-size: 60%"></div>
    </div>
    <div data-state="refreshing" hidden>
      <p>Showing the last loaded results while the list refreshes.</p>
      <ol><li>Invoices Q3 · overdue</li><li>Renewals · next 30 days</li></ol>
    </div>
    <div data-state="empty_first_use" hidden>
      <h3>No saved searches yet</h3>
      <p>Save a search to reuse its filters the next time you open this page.</p>
      <button type="button">Save current search</button>
    </div>
    <div data-state="empty_cleared" hidden>
      <p>Saved search "Renewals" deleted.</p>
      <button type="button" class="secondary">Undo</button>
    </div>
    <div data-state="no_results" hidden>
      <h3>No saved searches match "invoices Q3"</h3>
      <p>The search covers names only. The query and the folder filter are still active.</p>
      <button type="button" class="secondary">Clear filters</button>
    </div>
    <div data-state="error" hidden>
      <p class="alert" role="alert">We could not load saved searches. Your filters were not changed.</p>
      <button type="button">Retry</button>
    </div>
    <div data-state="offline" hidden>
      <p class="banner">You are offline. Showing searches saved on this device; deleting is unavailable.</p>
      <ol><li>Invoices Q3 · overdue</li><li>Renewals · next 30 days</li></ol>
    </div>
    <div data-state="partial" hidden>
      <p>Showing 20 of 214 saved searches. Two shared folders could not be read.</p>
      <ol><li>Invoices Q3 · overdue</li><li>Renewals · next 30 days</li></ol>
      <button type="button" class="secondary">Retry the missing folders</button>
    </div>
    <div data-state="success" hidden>
      <p>"Invoices Q3" was saved to your account.</p>
      <ol><li>Invoices Q3 · overdue</li><li>Renewals · next 30 days</li></ol>
    </div>
    <div data-state="long_content" hidden>
      <p>Showing 20 of 214 saved searches.</p>
      <ol><li>Invoices Q3 · overdue</li><li>Renewals · next 30 days</li><li>Unpaid estimates · this month</li></ol>
      <button type="button" class="secondary">Show 20 more (214 total)</button>
    </div>
  </section>
</main>
<script>
  const panel = document.querySelector("#panel");
  const status = document.querySelector("#status");
  const labels = {
    loading: "Loading saved searches.",
    refreshing: "Refreshing saved searches. Previous results stay visible.",
    empty_first_use: "No saved searches yet. Save current search.",
    empty_cleared: "Saved search deleted. Undo is available.",
    no_results: "No saved searches match the current query. Clear filters is available.",
    error: "Saved searches could not be loaded. Retry is available.",
    offline: "You are offline. Local saved searches are shown.",
    partial: "Showing 20 of 214 saved searches. Two folders are unavailable.",
    success: "Saved Invoices Q3.",
    long_content: "Showing 20 of 214 saved searches. Show 20 more.",
  };
  const sections = [...panel.querySelectorAll("[data-state]")];

  function show(state) {
    panel.setAttribute("aria-busy", String(state === "loading" || state === "refreshing"));
    for (const section of sections) section.hidden = section.dataset.state !== state;
    status.textContent = labels[state];
  }

  for (const input of document.querySelectorAll('input[name="state"]')) {
    input.addEventListener("change", () => show(input.value));
  }
  show(document.querySelector('input[name="state"]:checked').value);
</script>
</body>
</html>
```

## По шагам
1. Назовите область и все асинхронные источники, которые её питают; выпишите список состояний до работы с интерфейсом.
2. Заполните `states.txt` для области: что видит пользователь, какое действие предложено и что объявляется для каждого состояния.
3. Запустите гейт состояний и исправьте каждую отсутствующую или пустую строку; разделите «пустоту» на первый вход, очищено и нет результатов, если они различаются.
4. Соберите образец по матрице и держите одну модель состояний (переключатель `data-state` или аналог) вместо разрозненных булевых флагов.
5. Проверьте область на 320 px и на десктопной ширине; убедитесь, что `aria-busy` стоит во время загрузки, а текст успеха и ошибки объявляется.
6. Проиграйте неудобные сценарии: медленная сеть, тайм-аут и «Повторить», обновление при видимых данных, удаление офлайн, 200+ строк.
7. Запишите матрицу рядом с компонентом или в дизайн-спеку (`design/design-spec-md`), чтобы состояния пережили следующий рефакторинг.

## Валидация
- Гейт состояний завершается с кодом 0 на заполненной матрице и с кодом 1 и строками `missing:`, когда у обязательного состояния нет видимого или объявленного ответа.
- Образец переключает все десять состояний без скачков раскладки; панель держит минимальную высоту, элементы управления — не ниже 44 px.
- Загрузка и обновление ставят `aria-busy`; ошибка использует `role="alert"` внутри области; вежливые обновления — `role="status"`.
- Состояния ошибки, офлайна и частичных данных сохраняют контент или ввод и предлагают одно ясное следующее действие; ни одно состояние не показывает бесконечный спиннер.
- Это образец и статический аудит, а не тест со скринридером и не заявление о соответствии WCAG.

## Решение проблем
- Пустое состояние говорит «Нет данных» после упавшего запроса: разделите условие на ошибку, офлайн и пустоту; проверяйте результат запроса до отрисовки списка.
- Экран прыгает между состояниями: зарезервируйте `min-block-size` области и держите строки скелетона высотой с финальную строку.
- Обновление очищает список: оставляйте прежние данные отрисованными, пока `aria-busy` истинно, и подменяйте контент только при успехе.
- Пользователи скринридера ничего не слышат об успехе: держите сообщение в постоянном элементе `role="status"`, который уже есть в DOM; переключение `hidden` на контейнере может подавить объявление.
- Спиннер никогда не заканчивается: добавьте тайм-аут и путь повтора; у ожидающего состояния всегда должен быть выход.

## Первоисточники
- [W3C/WAI: Status Messages (SC 4.1.3)](https://www.w3.org/WAI/WCAG22/Understanding/status-messages.html)
- [W3C/WAI: Error Identification (SC 3.3.1)](https://www.w3.org/WAI/WCAG22/Understanding/error-identification.html)
- [W3C/WAI: Error Suggestion (SC 3.3.3)](https://www.w3.org/WAI/WCAG22/Understanding/error-suggestion.html)
- [W3C/WAI: Target Size (Minimum) (SC 2.5.8)](https://www.w3.org/WAI/WCAG22/Understanding/target-size-minimum.html)
- [MDN: aria-busy](https://developer.mozilla.org/en-US/docs/Web/Accessibility/ARIA/Reference/Attributes/aria-busy) · [MDN: aria-live](https://developer.mozilla.org/en-US/docs/Web/Accessibility/ARIA/Reference/Attributes/aria-live)
