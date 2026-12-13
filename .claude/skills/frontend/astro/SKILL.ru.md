---
name: astro
description: "Build content-focused websites with Astro: islands architecture, content collections, static generation, and integrations. Use for fast content sites."
category: frontend
tags: [astro, frontend, russian]
models: [sonnet, opus]
version: "1.1.0"
language: ru
original: astro
author: ssrjkk
---
# Astro

Создавайте и проверяйте контентные сайты на Astro 7 с Content Layer. Выбирайте статическую сборку, если публикации можно обновлять пересборкой.

## Когда использовать

- Astro подходит для документации, блогов и лендингов, где основной результат работы — HTML.
- Добавляйте «остров» для отдельного интерактивного элемента, а не для всей статичной страницы. Гидратация компонента UI-фреймворка требует соответствующей интеграции и директивы `client:*`.
- Если маршруту нужны данные или авторизация на каждый запрос, выберите адаптер для целевой платформы и отключите предрендеринг этого маршрута. Не включайте персональные данные в статическую сборку.

## Быстрый старт

Используйте версию Node, которую поддерживает установленная версия Astro. Пример проверен с Astro 7.5.1 и Node 24.24.0. В пустой папке выполните `npm install --save-exact astro@7.5.1`, затем создайте три файла ниже. Для обычного проекта используйте официальный генератор `npm create astro@latest`.

## Порядок работы

1. Определите схему до добавления контента. Используйте ID записи как входной параметр маршрута.
2. Применяйте один и тот же путь на странице-оглавлении и в `getStaticPaths()`; при смене опубликованных ID обновите перенаправления.
3. Перед публикацией проверьте сборку с корректным и некорректным frontmatter.

## Примеры

Сохраните второй блок в `src/content/posts/hello.md`, начиная с первого разделителя frontmatter.

```typescript
// src/content.config.ts
import { defineCollection } from "astro:content";
import { glob } from "astro/loaders";
import { z } from "astro/zod";

const posts = defineCollection({
  loader: glob({ base: "./src/content/posts", pattern: "**/*.md" }),
  schema: z.object({ title: z.string().min(1) }),
});

export const collections = { posts };
```

```markdown
---
title: Hello Astro
---
This post is **rendered Markdown**.
```

```astro
---
// src/pages/posts/[slug].astro
import { getCollection, render } from "astro:content";

export async function getStaticPaths() {
  const posts = await getCollection("posts");
  return posts.map((post) => ({ params: { slug: post.id }, props: { post } }));
}

const { post } = Astro.props;
const { Content } = await render(post);
---
<main>
  <h1>{post.data.title}</h1>
  <Content />
</main>
```

## Проверка

1. Запустите `npm exec -- astro build` и проверьте `dist/posts/hello/index.html`: в HTML должны быть `Hello Astro` и элемент `<strong>` для выделения Markdown. Пример работает без адаптера, UI-фреймворка и клиентского JavaScript.
2. Удалите заголовок из frontmatter: чистая сборка должна завершиться ошибкой схемы. Восстановите его перед коммитом.
3. Для интерактивной страницы соберите реальный маршрут и проверьте скрипты и работу страницы в браузере. Сравните объём JS с островом и без него; выбирайте `client:visible`, только если элемент может оставаться неактивным до появления в области просмотра.

## Диагностика

- Коллекция не обнаружена: имя в `src/content.config.ts` должно совпадать с аргументом `getCollection()`. Проверьте папку и шаблон загрузчика.
- Динамический маршрут не создан: при предрендеринге нужен `getStaticPaths()`; ключ результата должен совпадать с параметром имени файла. Для вложенных путей, занимающих несколько сегментов, предусмотрите rest-параметр.
- Виджет отображается, но не реагирует: проверьте интеграцию и директиву гидратации. Серверный рендеринг HTML не запускает код на клиенте.

## Источники

- [Коллекции контента](https://docs.astro.build/en/guides/content-collections/)
- [Маршрутизация](https://docs.astro.build/en/guides/routing/)
- [Островная архитектура](https://docs.astro.build/en/concepts/islands/)
- [Переход на Astro 7](https://docs.astro.build/en/guides/upgrade-to/v7/)
