---
name: angular
description: "Build Angular apps with components, signals, services, dependency injection, and testing. Use for structured frontends."
category: frontend
tags: [angular, typescript, components, signals, dependency-injection, rxjs]
models: [sonnet, opus, gpt-6, gemini-3, glm-5]
version: 1.0.0
created: 2026-09-29
updated: 2026-09-29
author: ssrjkk
---
# Angular

> Use Angular for a structured application that benefits from integrated routing, dependency injection and TypeScript tooling. Start with local signals; introduce shared state only when independent features need it.

## When to Use

Use `signal` for owned mutable state, `computed` for pure derivation, and effects for side effects, not copies of other signals. Standalone components do not require NgModules. Use typed inputs and outputs for component boundaries.

## Quick Start

Use Node.js 24.15+ in the 24.x line and Angular CLI 22. The scaffold manages compatible Angular and TypeScript versions.

```bash
npx --yes @angular/cli@22 new task-board --defaults --routing=false --skip-git --skip-tests --package-manager=npm
cd task-board
```

## Examples

Replace `src/main.ts` with this standalone app; leave `<app-root>` in `src/index.html`.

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

## Step-by-Step

1. Keep writable task data in the page component.
2. Derive the visible rows and remaining count from the same data.
3. Bind the controls, then verify the empty list and restore the filter.

## Validation

1. Confirm both tasks are visible and the status reads `Remaining: 1`.
2. Turn on `Open only`; the completed task disappears. Turn it off and verify the completed task remains checked.
3. Turn the filter on again and mark the first task done. Expect `Remaining: 0` and `No matching tasks`. Remove the filter and verify both tasks are checked.

## Best Practices

Match the provider scope to the service lifetime. Register `provideHttpClient()` before injecting `HttpClient`. Account for loading and failure and use `switchMap` when a newer request should replace a stale one. For manually subscribed streams, call `takeUntilDestroyed` inside an injection context or pass a `DestroyRef`.

## Troubleshooting

If a row does not update, check that you pass a new array or object to the signal rather than mutating the previous value in place. Missing HTTP providers are a configuration problem, not a change-detection problem. The example does not cover HTTP, routing or SSR.

## References

- [Version compatibility](https://angular.dev/reference/versions)
- [Signals](https://angular.dev/guide/signals)
- [Template control flow](https://angular.dev/guide/templates/control-flow)
- [HTTP setup](https://angular.dev/guide/http/setup)
