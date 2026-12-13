---
name: angular
description: "Build Angular apps with components, signals, services, dependency injection, and testing. Use for structured frontends."
category: frontend
tags: [angular, frontend, russian]
models: [sonnet, opus]
version: "1.0"
language: ru
original: angular
author: ssrjkk
---
# Angular

> Angular подходит приложению, которому нужны встроенные маршрутизация, внедрение зависимостей и инструменты TypeScript. Начните с локальных сигналов; разделяйте состояние, только если оно нужно независимым частям приложения.

## Когда использовать

Храните собственное состояние в `signal`, чистые вычисления делайте через `computed`, а эффекты оставьте для побочных действий, не для копирования сигналов. Standalone-компонентам не нужны NgModules. Типизируйте входы и выходы компонентов.

## Быстрый старт

Используйте Node.js 24.15+ из ветки 24.x и Angular CLI 22. Генератор установит совместимые версии Angular и TypeScript.

```bash
npx --yes @angular/cli@22 new task-board --defaults --routing=false --skip-git --skip-tests --package-manager=npm
cd task-board
```

## Пример

Замените `src/main.ts` этим standalone-приложением, оставив `<app-root>` в `src/index.html`.

<!-- frontend-framework-smoke -->
```typescript
import { ChangeDetectionStrategy, Component, computed, signal } from '@angular/core';
import { bootstrapApplication } from '@angular/platform-browser';

@Component({
  selector: 'app-root',
  standalone: true,
  changeDetection: ChangeDetectionStrategy.OnPush,
  template: `
    <h1>Task board</h1>
    <p role="status">Remaining: {{ remaining() }}</p>
    <label><input type="checkbox" [checked]="onlyOpen()" (change)="onlyOpen.set(!onlyOpen())"> Open only</label>
    <ul>
      @for (task of visible(); track task.id) {
        <li><label><input type="checkbox" [checked]="task.done" (change)="toggle(task.id)"> {{ task.title }}</label></li>
      } @empty {
        <li>No matching tasks</li>
      }
    </ul>
  `,
})
class TaskBoard {
  private readonly tasks = signal([
    { id: 1, title: 'Write notes', done: false },
    { id: 2, title: 'Review changes', done: true },
  ]);
  protected readonly onlyOpen = signal(false);
  protected readonly visible = computed(() =>
    this.onlyOpen() ? this.tasks().filter(task => !task.done) : this.tasks(),
  );
  protected readonly remaining = computed(() => this.tasks().filter(task => !task.done).length);

  protected toggle(id: number) {
    this.tasks.update(tasks =>
      tasks.map(task => task.id === id ? { ...task, done: !task.done } : task),
    );
  }
}

bootstrapApplication(TaskBoard).catch(console.error);
```

```bash
npm run build
npm start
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

Область провайдера должна соответствовать времени жизни сервиса. Зарегистрируйте `provideHttpClient()` перед внедрением `HttpClient`. Обработайте загрузку и ошибку; используйте `switchMap`, если новый запрос должен заменить устаревший. Для ручной подписки вызовите `takeUntilDestroyed` в контексте инъекции или передайте `DestroyRef`.

## Устранение неполадок

Если строка не обновляется, передавайте сигналу новый массив или объект вместо мутации старого значения на месте. Отсутствие провайдера HTTP относится к конфигурации, не к обнаружению изменений. Пример не проверяет HTTP, маршрутизацию и SSR.

## Источники

- [Version compatibility](https://angular.dev/reference/versions)
- [Signals](https://angular.dev/guide/signals)
- [Template control flow](https://angular.dev/guide/templates/control-flow)
- [HTTP setup](https://angular.dev/guide/http/setup)
