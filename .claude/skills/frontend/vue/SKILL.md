---
name: vue
description: "Build reactive user interfaces with Vue 3: Composition API, reactivity, components, state, and tooling. Use for any Vue-based UI work."
category: frontend
tags: [vue, vue3, javascript, typescript, frontend, reactivity, components]
models: [sonnet, opus, gpt-6, gemini-3, glm-5]
version: 1.0.0
created: 2026-09-26
updated: 2026-09-28
author: ssrjkk
---
# Vue

> Use Vue for incrementally adopting reactivity or building a full application with single-file components. Keep component state local until independent features need to share it.

## When to Use

A `ref` can hold both objects and primitives. Use `.value` in script; top-level refs unwrap in templates. Key each `v-for` item by a stable ID, not the index, so a form control stays attached to the correct data.

## Quick Start

Use Node.js 24.x. Select TypeScript in the official scaffold; Router and Pinia are not needed.

```bash
npm create vue@latest task-board
cd task-board
npm install
```

## Examples

Replace `src/App.vue` with this component. If you picked the demo scaffold, you can remove demo CSS imports from `src/main.ts`.

<!-- frontend-framework-smoke -->
```vue
<script setup lang="ts">
import { computed, ref } from 'vue'

const tasks = ref([
  { id: 1, title: 'Write notes', done: false },
  { id: 2, title: 'Review changes', done: true },
])
const onlyOpen = ref(false)
const visible = computed(() => onlyOpen.value ? tasks.value.filter(task => !task.done) : tasks.value)
const remaining = computed(() => tasks.value.filter(task => !task.done).length)
</script>

<template>
  <h1>Task board</h1>
  <p role="status">Remaining: {{ remaining }}</p>
  <label><input v-model="onlyOpen" type="checkbox"> Open only</label>
  <ul>
    <li v-for="task in visible" :key="task.id">
      <label><input v-model="task.done" type="checkbox"> {{ task.title }}</label>
    </li>
    <li v-if="visible.length === 0">No matching tasks</li>
  </ul>
</template>
```

```bash
npx vue-tsc --build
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

Use `computed` instead of maintaining a watched copy of a filtered list or total. Use watchers for side effects, and cancel stale requests when necessary. Leave child props read-only and notify the owner through an emitted event or callback.

## Troubleshooting

A plain Vite build does not guarantee template type checking; run the explicit Vue checker. If a destructured property stops updating, access it through the original reactive object or use `toRef`. The example does not cover Pinia or SSR.

## References

- [Quick start](https://vuejs.org/guide/quick-start.html)
- [Computed properties](https://vuejs.org/guide/essentials/computed.html)
- [Keyed lists](https://vuejs.org/guide/essentials/list.html)
- [TypeScript tooling](https://vuejs.org/guide/typescript/overview.html)
