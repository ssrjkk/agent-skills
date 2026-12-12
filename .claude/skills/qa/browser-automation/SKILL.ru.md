---
name: browser-automation
description: "Verify browser UI with Playwright: accessible locators, explicit assertions, controlled network fixtures, and CI."
category: qa
tags: [playwright, browser, e2e, testing, automation, fixtures, selectors]
models: [sonnet, opus]
version: 1.1.0
language: ru
original: browser-automation
author: ssrjkk
---
# Автоматизация браузера

Используй Playwright, чтобы проверить действия пользователя и то, что он видит. Подменяй ответы API для диагностики интерфейса; для реального сервиса держи отдельную интеграционную проверку.

## Быстрый старт

Создай виртуальное окружение и установи Playwright для Python и Chromium. На чистом Linux-раннере команда `python -m playwright install --with-deps chromium` установит браузер и системные библиотеки.

```bash
python -m pip install playwright
python -m playwright install chromium
python browser_contract.py
```

Сохрани следующий блок как `browser_contract.py`. Он запускает три независимых контекста браузера на учебной странице, которую сам выдаёт из памяти. Сторонний сайт, сервер и учётные данные не нужны.

## Примеры

```python
import os
from urllib.parse import parse_qs, urlsplit

from playwright.sync_api import expect, sync_playwright

ORIGIN = "https://fixture.test"
PAGE = """<!doctype html>
<html lang="en"><meta charset="utf-8"><title>Catalog fixture</title>
<form>
  <label>Search <input name="q" required></label>
  <button>Find</button>
</form>
<p role="status"></p>
<ul aria-label="Results"></ul>
<script>
const form = document.querySelector("form");
const status = document.querySelector("[role=status]");
const list = document.querySelector("ul");
form.addEventListener("submit", async (event) => {
  event.preventDefault();
  list.replaceChildren();
  status.textContent = "Searching";
  try {
    const r = await fetch("/api/search?" + new URLSearchParams(new FormData(form)));
    if (!r.ok) throw new Error("Search failed");
    const {items} = await r.json();
    for (const name of items) {
      const li = document.createElement("li");
      li.textContent = name;
      list.append(li);
    }
    status.textContent = items.length ? "Results found" : "No matches";
  } catch {
    status.textContent = "Search unavailable";
  }
});
</script></html>
"""


def check(browser, http_status, items, expected_label):
    with browser.new_context(service_workers="block") as context:
        context.set_default_timeout(3_000)
        page = context.new_page()
        calls = []
        unexpected = []
        errors = []
        page.on("pageerror", lambda error: errors.append(str(error)))

        def intercept(route):
            url = urlsplit(route.request.url)
            if url.scheme == "https" and url.netloc == "fixture.test":
                if url.path == "/":
                    route.fulfill(content_type="text/html; charset=utf-8", body=PAGE)
                    return
                if url.path == "/api/search":
                    calls.append((route.request.method, parse_qs(url.query)))
                    route.fulfill(status=http_status, json={"items": items})
                    return
            unexpected.append(route.request.url)
            route.abort()

        context.route("**/*", intercept)
        page.goto(ORIGIN, wait_until="domcontentloaded")
        page.get_by_role("textbox", name="Search").fill("pytest basics")
        page.get_by_role("button", name="Find").click()
        expect(page.get_by_role("status")).to_have_text(expected_label, timeout=3_000)
        expect(page.get_by_role("listitem")).to_have_count(len(items), timeout=3_000)
        if items:
            expect(page.get_by_role("listitem")).to_have_text(items, timeout=3_000)
        assert calls == [("GET", {"q": ["pytest basics"]})], calls
        assert not errors, errors
        assert not unexpected, unexpected


with sync_playwright() as playwright:
    browser = playwright.chromium.launch(
        executable_path=os.environ.get("PLAYWRIGHT_CHROMIUM_EXECUTABLE") or None
    )
    try:
        check(browser, 200, ["pytest"], "Results found")
        check(browser, 200, [], "No matches")
        check(browser, 503, [], "Search unavailable")
    finally:
        browser.close()
print("browser contract: 3 cases passed")
```

Ожидаемый вывод: `browser contract: 3 cases passed`. Ошибка браузера, пропущенный запрос, неверный параметр или неправильное состояние интерфейса приводят к ошибке команды. При сбое API тест ждёт видимое сообщение об ошибке, а не пустой результат.

## Когда использовать

- Загрузка, пустая выдача и ошибка сервера должны выглядеть и вести себя по-разному.
- Форма должна отправлять именно то, что ввёл пользователь, а не просто открывать следующий экран.
- Если риск в совместимости ответа, а не в интерфейсе, нужна отдельная проверка контракта бэкенда.

## Пошагово

1. До запуска браузера зафиксируй ожидаемый запрос и видимый результат.
2. Зарегистрируй обработчики в новом контексте до навигации. Неожиданный запрос ломает тест.
3. Отправь данные через форму и проверь и видимый статус, и сами строки результата.
4. Повтори для успешной пустой выдачи и ошибки сервера, чтобы исключить общий запасной ответ.

## Валидация

Замени сообщение об ошибке на `No matches`. Первые два сценария останутся корректными, но последний обязан отклонить неверную подпись. Верни исходное сообщение и повтори запуск. Если браузер не дошёл до навигации, сначала проверь установку: это ещё не ошибка контракта интерфейса.

## Практика

- Выбирай элементы по доступной роли и подписи. Для списка проверяй содержимое и состояние, которое видит пользователь.
- Дожидайся конкретного состояния интерфейса через утверждение, а не через паузу или `networkidle`. Жди определённый сетевой ответ только там, где он входит в контракт.
- Регистрируй маршруты до навигации. В этой изолированной проверке отключай service worker, чтобы он не обходил перехват. Не разрешай тесту незаметно обращаться к публичным сервисам.
- Прежде чем включать ретраи, исправь изоляцию тестов, данные и ожидания. Успех со второй попытки означает нестабильность, а не исправление.
- Пример не проверяет продакшен-бэкенд, авторизацию, CORS, service worker или скорость. Для этого добавь проверки в своём тестовом окружении.

## Источники

- [Playwright: подмена API](https://playwright.dev/python/docs/mock)
- [Playwright: утверждения](https://playwright.dev/python/docs/test-assertions)
- [Playwright: работа с сетью](https://playwright.dev/python/docs/network)
