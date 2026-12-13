---
name: react-19
description: "Build and validate accessible interactive React 19 form Actions."
category: frontend
tags: [react, ui, javascript, typescript, frontend, components]
models: [sonnet, opus, gpt-6, gemini-3, glm-5]
version: 1.1.0
author: ssrjkk
created: 2026-09-20
updated: 2026-12-13
---

# React 19

> Validate form input and show feedback with a client Action.

## Quick Start
Start in a clean directory with Node.js 22.12+ (Node.js 24 recommended).

```bash
mkdir react-action-lab
cd react-action-lab
npm init -y
npm install --save-exact react@19.3.1 react-dom@19.3.1
npm install --save-dev --save-exact vite@8.4.2
```

## When to Use
- Use for local mutations with asynchronous pending and result state.
- Vite alone does not provide React Server Components. Use an RSC framework if a server/client component boundary is required.

## Best Practices
- Pass the **returned** Action to the form; the original callback takes previous state and submitted data.
- Associate labels with inputs and put feedback in a status region.
- React Compiler is a separate build integration.

## Dependencies
Install matching React and React DOM versions. The snippet uses React/React DOM 19.3.1, Vite 8.4.2, and no backend.

## Examples
Create these files in the new lab directory.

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

## Step-by-Step
1. Build the bundle.
2. Preview it at http://127.0.0.1:5174.
3. Stop with Ctrl+C.

```bash
npx vite build
npx vite preview --host 127.0.0.1 --port 5174 --strictPort
```

## Validation
Submit spaces: see the error and `Accepted: 0`. Submit `Ada`: the button disables until the status becomes `Hello, Ada!` and the count changes to 1. This example checks a client interaction only, not persistence or server rendering.

## Troubleshooting
React resets uncontrolled inputs when an Action completes without throwing, even when it returns validation feedback. Use controlled values or updated defaults if invalid input must be preserved. Avoid the deprecated Create React App for new labs.

[useActionState](https://react.dev/reference/react/useActionState) · [Form Actions](https://react.dev/reference/react-dom/components/form) · [Compiler](https://react.dev/learn/react-compiler) · [Create React App deprecation](https://react.dev/blog/2025/02/14/sunsetting-create-react-app)
