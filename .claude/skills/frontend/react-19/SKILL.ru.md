---
name: react-19
description: "Создавайте и проверяйте доступные интерактивные формы React 19 с Actions."
category: frontend
tags: [react-19, frontend, russian]
models: [sonnet, opus]
version: 1.1
author: ssrjkk
language: ru
original: react-19
---

# React 19

> Проверяйте ввод и показывайте результат через клиентский Action.

## Быстрый старт
Начните в пустом каталоге с Node.js 22.12+ (рекомендуется Node.js 24).

```bash
mkdir react-action-lab
cd react-action-lab
npm init -y
npm install --save-exact react@19.3.1 react-dom@19.3.1
npm install --save-dev --save-exact vite@8.4.2
```

## Когда использовать
- Для локальных изменений с состояниями ожидания и результата.
- Vite сам не предоставляет React Server Components. Для разделения серверных и клиентских компонентов нужен фреймворк с поддержкой RSC.

## Лучшие практики
- Передавайте форме **возвращённый** Action: исходная функция принимает предыдущее состояние и данные формы.
- Свяжите подпись с полем и выводите обратную связь в область статуса.
- React Compiler подключается отдельно на этапе сборки.

## Зависимости
Устанавливайте одинаковые версии React и React DOM. В примере 19.3.1, Vite 8.4.2 и нет сервера данных.

## Примеры
Создайте эти файлы в каталоге лаборатории.

`index.html`

```html
<!doctype html>
<html lang="en">
  <head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>React Action lab</title>
  </head>
  <body>
    <div id="root"></div>
    <script type="module" src="/src.jsx"></script>
  </body>
</html>
```

`src.jsx`

```jsx
import React, { useActionState } from "react";
import { createRoot } from "react-dom/client";

async function submit(previous, data) {
  const name = data.get("name");
  const cleaned = typeof name === "string" ? name.trim() : "";
  // Local latency so the pending state is visible; no network call.
  await new Promise((resolve) => setTimeout(resolve, 700));
  if (!cleaned || cleaned.length > 40) {
    return { ...previous, message: "Enter a name of 1–40 characters." };
  }
  return { count: previous.count + 1, message: `Hello, ${cleaned}!` };
}

function Greeting() {
  const [state, action, pending] = useActionState(submit, { count: 0, message: "" });
  return (
    <main>
      <h1>Greeting lab</h1>
      <form action={action}>
        <label htmlFor="name">Name</label>
        <input id="name" name="name" />
        <button disabled={pending}>{pending ? "Submitting…" : "Greet"}</button>
      </form>
      <p role="status">{state.message}</p>
      <p>Accepted: {state.count}</p>
    </main>
  );
}

createRoot(document.getElementById("root")).render(<Greeting />);
```

## По шагам
1. Соберите приложение.
2. Откройте http://127.0.0.1:5174.
3. Завершите работу через Ctrl+C.

```bash
npx vite build
npx vite preview --host 127.0.0.1 --port 5174 --strictPort
```

## Проверка
Отправьте пробелы: появятся ошибка и `Accepted: 0`. Отправьте `Ada`: кнопка отключится до появления `Hello, Ada!`, счётчик изменится на 1. Пример проверяет клиентское взаимодействие, но не сохранение или серверный рендеринг.

## Решение проблем
React сбрасывает неуправляемые поля, если Action завершился без исключения, даже при возврате ошибки проверки. Чтобы сохранить ввод, используйте управляемые поля или обновите значение по умолчанию. Не создавайте новые примеры через устаревший Create React App.

[useActionState](https://react.dev/reference/react/useActionState) · [Form Actions](https://react.dev/reference/react-dom/components/form) · [Compiler](https://react.dev/learn/react-compiler) · [Create React App deprecation](https://react.dev/blog/2025/02/14/sunsetting-create-react-app)
