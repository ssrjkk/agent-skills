---
name: svelte
description: "Build reactive UIs with Svelte 5: runes, stores, components, and transitions. Use for efficient interactive frontends."
category: frontend
tags: [svelte, frontend, russian]
models: [sonnet, opus]
version: "1.0"
language: ru
original: svelte
author: ssrjkk
---
# Svelte

> Svelte удобен, когда хочется компактных компонентов с компиляцией. SvelteKit добавляет маршрутизацию, SSR и загрузку серверных данных. Код клиентского runtime в Svelte есть там, где он нужен.

## Когда использовать

`$state` делает массив и простые объекты в примере реактивными. Для чистых вычислений используйте `$derived`, для входов — `$props`, для событий — callback props. Строкам списка с полями формы задавайте стабильные ID.

## Быстрый старт

Используйте Node.js 24.x и официальный Svelte CLI. Команда создаст минимальный проект SvelteKit с TypeScript.

```bash
npx sv create task-board --template minimal --types ts --no-add-ons --install npm
cd task-board
```

## Пример

Замените `src/routes/+page.svelte`. Для примера нужен Svelte 5; используется только локальное состояние компонента.

<!-- frontend-framework-smoke -->
```svelte
<script lang="ts">
  let tasks = $state([
    { id: 1, title: 'Write notes', done: false },
    { id: 2, title: 'Review changes', done: true },
  ]);
  let onlyOpen = $state(false);
  let visible = $derived(onlyOpen ? tasks.filter(task => !task.done) : tasks);
  let remaining = $derived(tasks.filter(task => !task.done).length);
</script>

<h1>Task board</h1>
<p role="status">Remaining: {remaining}</p>
<label><input type="checkbox" bind:checked={onlyOpen} /> Open only</label>
<ul>
  {#each visible as task (task.id)}
    <li><label><input type="checkbox" bind:checked={task.done} /> {task.title}</label></li>
  {:else}
    <li>No matching tasks</li>
  {/each}
</ul>
```

```bash
npm run check
npm run build
npm run dev
```

## Пошаговая сборка

1. Храните изменяемые задачи в компоненте страницы.
2. Вычисляйте видимые строки и остаток из одних и тех же данных.
3. Привяжите поля, затем проверьте пустой список и отключите фильтр.

## Проверка

1. Убедитесь, что видны обе задачи, а статус показывает `Remaining: 1`.
2. Включите `Open only`: выполненная задача исчезает. Отключите фильтр и проверьте, что отметка сохранилась.
3. Снова включите фильтр и отметьте первую задачу выполненной. Ожидайте `Remaining: 0` и `No matching tasks`. Снимите фильтр и проверьте обе отметки.

## Лучшие практики

Используйте хранилище или контекст, когда состояние нужно нескольким потребителям. Не храните данные отдельных пользователей в глобальных переменных серверного модуля SvelteKit. Универсальный load может работать при SSR, поэтому к браузерным API обращайтесь в клиентском коде, например `onMount`. Если зарегистрировали ресурсы, верните синхронную функцию очистки.

## Устранение неполадок

Если значение перестало обновляться после деструктуризации, обращайтесь к реактивному объекту напрямую или используйте вычисление. Не пересоздавайте keyed-блок ради перерисовки. Пример не проверяет SSR, серверные маршруты и размер сборки.

## Источники

- [CLI create](https://svelte.dev/docs/cli/sv-create)
- [State](https://svelte.dev/docs/svelte/$state)
- [Derived state](https://svelte.dev/docs/svelte/$derived)
- [Lifecycle](https://svelte.dev/docs/svelte/lifecycle-hooks)
- [SvelteKit state management](https://svelte.dev/docs/kit/state-management)
