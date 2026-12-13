---
name: vue
description: "Build reactive user interfaces with Vue 3: Composition API, reactivity, components, state, and tooling. Use for any Vue-based UI work."
category: frontend
tags: [vue, frontend, russian]
models: [sonnet, opus]
version: "1.0"
language: ru
original: vue
author: ssrjkk
---
# Vue

> Vue подходит как для постепенного внедрения реактивности, так и для полноценного приложения на однофайловых компонентах. Храните состояние в компоненте, пока оно не понадобится нескольким независимым частям приложения.

## Когда использовать

В `ref` можно хранить объект или примитив. В скрипте обращайтесь к `.value`; в шаблоне refs верхнего уровня разворачиваются автоматически. В `v-for` выбирайте стабильный ID, не индекс, чтобы поля формы оставались привязаны к правильным данным.

## Быстрый старт

Используйте Node.js 24.x. В генераторе выберите TypeScript; Router и Pinia не нужны.

```bash
npm create vue@latest task-board
cd task-board
npm install
```

## Пример

Замените `src/App.vue`. Если выбрали демо-шаблон, при желании удалите импорты демонстрационных стилей из `src/main.ts`.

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

## Пошаговая сборка

1. Храните изменяемые задачи в компоненте страницы.
2. Вычисляйте видимые строки и остаток из одних и тех же данных.
3. Привяжите поля, затем проверьте пустой список и отключите фильтр.

## Проверка

1. Убедитесь, что видны обе задачи, а статус показывает `Remaining: 1`.
2. Включите `Open only`: выполненная задача исчезает. Отключите фильтр и проверьте, что отметка сохранилась.
3. Снова включите фильтр и отметьте первую задачу выполненной. Ожидайте `Remaining: 0` и `No matching tasks`. Снимите фильтр и проверьте обе отметки.

## Лучшие практики

Вычисляйте отфильтрованный список и итог через `computed`, не поддерживайте копию через watcher. Watcher подходит для побочного действия; при необходимости отменяйте устаревшие запросы. Не меняйте props в потомке, сообщайте владельцу об изменении через событие или callback.

## Устранение неполадок

Сам Vite не гарантирует проверку типов шаблона: явно запустите Vue type checker. Если свойство перестало обновляться после деструктуризации, обращайтесь через исходный реактивный объект или `toRef`. Пример не проверяет Pinia и SSR.

## Источники

- [Quick start](https://vuejs.org/guide/quick-start.html)
- [Computed properties](https://vuejs.org/guide/essentials/computed.html)
- [Keyed lists](https://vuejs.org/guide/essentials/list.html)
- [TypeScript tooling](https://vuejs.org/guide/typescript/overview.html)
