---
name: form-ux-audit
description: "Проверьте и пересоберите веб-форму так, чтобы подписи, момент валидации, ошибки, токены автозаполнения и ожидание работали с клавиатурой и скринридером."
category: design
tags: [forms, design, ux, validation, autofill, accessibility, frontend]
models: [sonnet, opus, gpt-6, gemini-3, glm-5]
version: 1.0.0
created: 2026-12-21
updated: 2026-12-21
language: ru
original: form-ux-audit
author: ssrjkk
---

# Аудит UX форм

> Форму судят по худшему моменту: ошибке, ожиданию или полю, которое браузер отказался автозаполнять.

## Быстрый старт
1. Выпишите каждое поле с подписью, подсказкой, текстом ошибки, `type`, `autocomplete` и `inputmode` в одну таблицу.
2. Сверьте таблицу с правилами ниже: постоянные подписи, конкретные ошибки, нативные токены автозаполнения, состояние ожидания.
3. Сохраните проверки как `fields.py` из раздела «Примеры», запустите их и пересоберите разметку с этим контрактом формы.

## Когда использовать
- Когда форма показывает ошибки только красной рамкой, очищает ответы при сбое или валидирует на каждое нажатие клавиши.
- Когда регистрация, оплата, бронирование или настройки тормозят, потому что браузер их не автозаполняет.
- Когда кнопку отправки можно нажать дважды, а ожидающий запрос оставляет пользователя без обратной связи.
- Для обвязки React 19 form Actions смотрите `frontend/react-19`; для страницы вокруг формы — `design/landing-page-pro`.

## Лучшие практики
- **Подписи остаются видимыми.** У каждого элемента управления есть `<label for>` вне поля; placeholder — это пример, а не подпись. Обязательность отмечайте в тексте подписи, а не цветом или голой звёздочкой, а подсказки связывайте через `aria-describedby`.
- **Валидируйте поздно, затем рано.** На первом проходе проверяйте поле на blur (только если пользователь что-то ввёл) и всё — при отправке; если у поля уже показана ошибка, перепроверяйте его на каждый ввод, чтобы ошибка исчезала сразу после исправления.
- **Ошибка объясняет, как исправить.** Одно сообщение на поле рядом с ним, `aria-invalid="true"` и связь сообщения через `aria-describedby`. При неудачной отправке покажите сводку ошибок со ссылками на поля и переведите на неё фокус — не полагайтесь только на цвет или тост.
- **Никогда не уничтожайте ответы.** Сохраняйте все значения после неудачной отправки или ошибки валидации; не сбрасывайте форму и не блокируйте поля, пока показана ошибка.
- **Используйте нативные токены автозаполнения.** `autocomplete="name|email|tel|postal-code|street-address|cc-number|current-password|new-password|one-time-code"`, `type="email|tel|number"` и `inputmode="numeric|decimal|tel|email"`, чтобы мобильные клавиатуры и менеджеры паролей делали правильное. `autocomplete="off"` — только там, где автозаполнение было бы ошибкой, например для числа мест.
- **Называйте состояние ожидания.** Блокируйте только кнопку отправки, оставляйте её на месте, меняйте текст («Бронируем…»), ставьте `aria-busy` на форму, предотвращайте двойную отправку и объявляйте результат в регионе `role="status"`. Кнопка — не ниже 44 px с видимым кольцом фокуса.
- **Одна колонка, логичный порядок.** Объединяйте связанные элементы в `<fieldset>` с `<legend>`; порядок Tab совпадает с визуальным; не дробите один вопрос на стоящие рядом поля.
- **Подтверждайте перед опасным.** Для оплаты или необратимых действий покажите шаг проверки или подтверждения и дайте вернуться назад без потери ввода.

## Зависимости
Для образца нужен современный браузер. Проверкам нужен Python 3.10+ и никаких пакетов.

## Примеры

Правила момента проверки, которые реализует образец:

```text
before the first submit: validate a field on blur, only when it is not empty
after a field shows an error: re-validate on input so the error clears as soon as it is fixed
on submit: validate every field, focus the error summary, keep all answers
while submitting: disable only the submit button, change its label, set aria-busy, announce the result
```

Как выглядит полезное сообщение:

```text
Good: "Enter an email like name@company.com."    says what to type
Good: "Enter a whole number from 1 to 6."         states the accepted range
Bad:  "Invalid input." / "Error 422."             blames the user or the server
Rules: one problem per message, next to its field, linked with aria-describedby, and repeated in the error summary.
```

Аудит полей и валидатор без зависимостей: код выхода 1 перечисляет каждое поле или ответ, нарушившие контракт.

```python
import re

FIELDS = (
    {"name": "full_name", "type": "text", "autocomplete": "name", "label": "Full name"},
    {"name": "email", "type": "email", "autocomplete": "email", "label": "Work email"},
    {"name": "seats", "type": "number", "autocomplete": "off", "inputmode": "numeric", "label": "Seats"},
)


def audit_fields(fields=FIELDS) -> list[str]:
    problems: list[str] = []
    for field in fields:
        if not str(field.get("label", "")).strip():
            problems.append(f"{field['name']}: missing persistent label")
        if field.get("type") == "email" and field.get("autocomplete") != "email":
            problems.append(f"{field['name']}: autocomplete should be email")
        if field.get("type") == "tel" and field.get("autocomplete") != "tel":
            problems.append(f"{field['name']}: autocomplete should be tel")
        if field.get("type") == "number" and field.get("inputmode") != "numeric":
            problems.append(f"{field['name']}: inputmode should be numeric")
    return problems


def validate(answers: dict[str, str]) -> dict[str, str]:
    errors: dict[str, str] = {}
    if not answers.get("full_name", "").strip():
        errors["full_name"] = "Enter the name for the badge."
    email = answers.get("email", "").strip()
    if not email:
        errors["email"] = "Enter your work email so we can send the ticket."
    elif not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email):
        errors["email"] = "Enter an email like name@company.com."
    seats = answers.get("seats", "").strip()
    if not seats.isdigit() or not 1 <= int(seats) <= 6:
        errors["seats"] = "Enter a whole number from 1 to 6."
    return errors


if __name__ == "__main__":
    problems = audit_fields() + [f"{name}: {message}" for name, message in validate({"full_name": "", "email": "name@", "seats": "9"}).items()]
    print("\n".join(problems) if problems else "Form OK")
    raise SystemExit(1 if problems else 0)
```

Запускаемый образец: сохраните как `index.html`. Подписи остаются видимыми, проверка идёт на blur и при отправке, фокус уходит на сводку ошибок, ответы сохраняются, а ожидание показывается без реального сетевого запроса.

```html
<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Workshop registration: form specimen</title>
<style>
  *, *::before, *::after { box-sizing: border-box; }
  body { margin: 0; font: 1rem/1.5 system-ui, sans-serif; color: #16202c; background: #f5f7fa; }
  main { max-inline-size: 34rem; margin-inline: auto; padding: 1rem; }
  h1 { font-size: 1.6rem; line-height: 1.2; }
  .field { margin-block-end: 1.1rem; }
  label { display: block; font-weight: 600; margin-block-end: .25rem; }
  .hint { margin: 0 0 .3rem; color: #44526a; font-size: .925rem; }
  input { inline-size: 100%; min-block-size: 44px; padding: .5rem .65rem; font: inherit; border: 1px solid #6b7890; border-radius: .5rem; background: #fff; color: inherit; }
  input[aria-invalid="true"] { border-color: #b42318; border-inline-start-width: .4rem; }
  input:focus-visible, a:focus-visible, button:focus-visible { outline: 3px solid #1b4fd8; outline-offset: 2px; }
  .error { margin: .35rem 0 0; color: #b42318; font-weight: 600; }
  .summary { border: 2px solid #b42318; border-radius: .5rem; padding: .75rem 1rem; margin-block-end: 1rem; background: #fdf1ef; }
  .summary h2 { font-size: 1.05rem; margin: 0 0 .25rem; }
  .summary ul { margin: 0; padding-inline-start: 1.2rem; }
  .summary a { color: #8f1c13; }
  button { min-block-size: 44px; padding: .5rem 1.1rem; border-radius: .5rem; border: 1px solid #1b4fd8; background: #1b4fd8; color: #fff; font: inherit; cursor: pointer; }
  button:disabled { background: #fff; color: #1b4fd8; border-style: dashed; cursor: progress; }
  #status { min-block-size: 1.5rem; font-weight: 600; }
</style>
</head>
<body>
<main>
  <h1>Workshop registration</h1>

  <div id="summary" class="summary" role="alert" tabindex="-1" hidden>
    <h2 id="summary-title"></h2>
    <ul id="summary-list"></ul>
  </div>

  <form id="registration" novalidate>
    <div class="field">
      <label for="full_name">Full name</label>
      <p class="hint" id="full_name_hint">As it should appear on the badge.</p>
      <input id="full_name" name="full_name" type="text" autocomplete="name" required aria-describedby="full_name_hint full_name_error">
      <p class="error" id="full_name_error" hidden></p>
    </div>
    <div class="field">
      <label for="email">Work email</label>
      <p class="hint" id="email_hint">We send the ticket here.</p>
      <input id="email" name="email" type="email" autocomplete="email" inputmode="email" required aria-describedby="email_hint email_error">
      <p class="error" id="email_error" hidden></p>
    </div>
    <div class="field">
      <label for="seats">Seats (1 to 6)</label>
      <p class="hint" id="seats_hint">One seat per colleague; you can add more later.</p>
      <input id="seats" name="seats" type="number" autocomplete="off" inputmode="numeric" min="1" max="6" step="1" required aria-describedby="seats_hint seats_error">
      <p class="error" id="seats_error" hidden></p>
    </div>
    <button type="submit" id="submit">Reserve seats</button>
    <p id="status" role="status"></p>
  </form>
</main>
<script>
  const form = document.querySelector("#registration");
  const summary = document.querySelector("#summary");
  const summaryTitle = document.querySelector("#summary-title");
  const summaryList = document.querySelector("#summary-list");
  const status = document.querySelector("#status");
  const submit = document.querySelector("#submit");
  const inputs = [...form.querySelectorAll("input")];

  function messageFor(input) {
    const value = input.value.trim();
    if (input.name === "full_name") return value ? "" : "Enter the name for the badge.";
    if (input.name === "email") {
      if (!value) return "Enter your work email so we can send the ticket.";
      return /^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(value) ? "" : "Enter an email like name@company.com.";
    }
    return /^[1-6]$/.test(value) ? "" : "Enter a whole number from 1 to 6.";
  }

  function renderError(input, message) {
    const error = document.querySelector(`#${input.id}_error`);
    error.textContent = message;
    error.hidden = !message;
    if (message) input.setAttribute("aria-invalid", "true");
    else input.removeAttribute("aria-invalid");
  }

  function validateField(input) {
    const message = messageFor(input);
    renderError(input, message);
    return message;
  }

  form.addEventListener("focusout", (event) => {
    if (event.target.matches("input") && event.target.value.trim()) validateField(event.target);
  });

  form.addEventListener("input", (event) => {
    if (event.target.matches("input") && event.target.getAttribute("aria-invalid") === "true") validateField(event.target);
  });

  form.addEventListener("submit", async (event) => {
    event.preventDefault();
    const failed = inputs.map((input) => [input, validateField(input)]).filter(([, message]) => message);
    if (failed.length) {
      summaryTitle.textContent = `Check ${failed.length} ${failed.length === 1 ? "field" : "fields"}`;
      summaryList.replaceChildren(...failed.map(([input, message]) => {
        const item = document.createElement("li");
        const link = document.createElement("a");
        link.href = `#${input.id}`;
        link.textContent = `${input.labels[0].textContent}: ${message}`;
        item.append(link);
        return item;
      }));
      summary.hidden = false;
      summary.focus();
      return;
    }
    summary.hidden = true;
    submit.disabled = true;
    submit.textContent = "Reserving…";
    form.setAttribute("aria-busy", "true");
    await new Promise((resolve) => setTimeout(resolve, 600));
    form.removeAttribute("aria-busy");
    submit.disabled = false;
    submit.textContent = "Reserve seats";
    status.textContent = `Reserved for ${document.querySelector("#email").value.trim()}. The ticket is on its way.`;
  });
</script>
</body>
</html>
```

## По шагам
1. Соберите инвентарь полей: подпись, подсказка, текст ошибки, `type`, `autocomplete`, `inputmode`, обязательность.
2. Запустите аудит полей; исправьте подписи, токены автозаполнения и режимы ввода до работы с кодом валидации.
3. Перепишите сообщения об ошибках так, чтобы каждое называло исправление; перенесите их к полям и свяжите через `aria-describedby`.
4. Реализуйте момент проверки из правил: blur для тронутых полей, input после ошибки, полная проверка при отправке.
5. Добавьте сводку ошибок со ссылками на поля, сделайте её фокусируемой и переводите на неё фокус при неудачной отправке; сохраняйте все ответы.
6. Добавьте ожидание только на кнопку отправки, заблокируйте двойную отправку, объявите успех в `role="status"`.
7. Проверьте только клавиатурой, с автозаполнением, со скринридером при возможности, на 320 px и при масштабе 200 %.

## Валидация
- `audit_fields()` не возвращает проблем на списке полей и ловит отсутствующую подпись, неверный `autocomplete` или отсутствующий `inputmode`.
- `validate()` возвращает три конкретных сообщения для плохих ответов из образца и пустой словарь для корректных; образец показывает те же тексты.
- Образец переводит фокус на сводку после неудачной отправки, ссылки доходят до каждого поля, ответы переживают ошибку, а ожидающая кнопка предотвращает вторую отправку.
- Порядок с клавиатуры совпадает с визуальным, у каждого элемента есть видимое кольцо фокуса, подписи остаются видны при заполненном поле.
- Это браузерный дымовой образец, а не заявление о соответствии WCAG и не аудит безопасности платежей.

## Решение проблем
- Ошибки появляются, пока пользователь впервые печатает: перенесите проверку с `input` на `blur`, пока поле не отправлено и не показывает ошибку.
- Автозаполнение заполняет не то поле: исправьте токен `autocomplete` и `name`; не добавляйте скрытые поля, которые путают менеджеры паролей.
- Скринридер пропускает сводку ошибок: держите на ней `role="alert"` или `role="status"` и заполняйте её только при отправке; сделайте её фокусируемой через `tabindex="-1"`.
- Нативные пузыри валидации перекрывают ваши сообщения: добавьте `novalidate` форме и сохраните `type`, `required` и `min`/`max` ради клавиатур и семантики.
- Кнопка остаётся заблокированной после сетевой ошибки: разблокируйте её в ветке ошибки, сохраните ответы и покажите ошибку внутри формы.

## Первоисточники
- [W3C/WAI: Labels or Instructions (SC 3.3.2)](https://www.w3.org/WAI/WCAG22/Understanding/labels-or-instructions.html)
- [W3C/WAI: Error Identification (SC 3.3.1)](https://www.w3.org/WAI/WCAG22/Understanding/error-identification.html)
- [W3C/WAI: Error Suggestion (SC 3.3.3)](https://www.w3.org/WAI/WCAG22/Understanding/error-suggestion.html)
- [W3C/WAI: Error Prevention (SC 3.3.4)](https://www.w3.org/WAI/WCAG22/Understanding/error-prevention-legal-financial-data.html)
- [MDN: autocomplete attribute](https://developer.mozilla.org/en-US/docs/Web/HTML/Reference/Attributes/autocomplete) · [WHATWG: autofill](https://html.spec.whatwg.org/multipage/form-control-infrastructure.html#autofill)
