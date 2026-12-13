---
name: svelte
description: "Build reactive UIs with Svelte 5: runes, stores, components, and transitions. Use for efficient interactive frontends."
category: frontend
tags: [svelte, sveltekit, javascript, runes, components, reactive]
models: [sonnet, opus, gpt-6, gemini-3, glm-5]
version: 1.0.0
created: 2026-09-29
updated: 2026-09-29
author: ssrjkk
---
# Svelte

> Use Svelte for compiler-driven UI in a compact component format. Choose SvelteKit when you also need routing, SSR or server data loading. Svelte still includes client runtime code where needed.

## When to Use

`$state` makes the array and plain objects in this example reactive. Use `$derived` for pure calculations, `$props` for inputs, and callback props for events. Key each list row that contains an input by a stable ID.

## Quick Start

Use Node.js 24.x and the official Svelte CLI. This creates a minimal SvelteKit project with TypeScript.

```bash
npx sv create task-board --template minimal --types ts --no-add-ons --install npm
cd task-board
```

## Examples

Replace `src/routes/+page.svelte`. The example requires Svelte 5 and uses local component state.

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

## Step-by-Step

1. Keep writable task data in the page component.
2. Derive the visible rows and remaining count from the same data.
3. Bind the controls, then verify the empty list and restore the filter.

## Validation

1. Confirm both tasks are visible and the status reads `Remaining: 1`.
2. Turn on `Open only`; the completed task disappears. Turn it off and verify the completed task remains checked.
3. Turn the filter on again and mark the first task done. Expect `Remaining: 0` and `No matching tasks`. Remove the filter and verify both tasks are checked.

## Best Practices

Use a store or context only when state spans consumers. Do not keep per-user state in SvelteKit server module globals. A universal load function may run during SSR; keep browser-only APIs in client code such as `onMount`. Return a synchronous cleanup function if you register resources there.

## Troubleshooting

If a value stops updating after destructuring, read it directly from the reactive object or derive it. Do not recreate keyed blocks just to force a render. The example does not verify SSR, server routes or bundle size.

## References

- [CLI create](https://svelte.dev/docs/cli/sv-create)
- [State](https://svelte.dev/docs/svelte/$state)
- [Derived state](https://svelte.dev/docs/svelte/$derived)
- [Lifecycle](https://svelte.dev/docs/svelte/lifecycle-hooks)
- [SvelteKit state management](https://svelte.dev/docs/kit/state-management)
