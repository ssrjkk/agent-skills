---
name: astro
description: "Build content-focused websites with Astro: islands architecture, content collections, static generation, and integrations. Use for fast content sites."
category: frontend
tags: [astro, static-site, islands, content-collections, ssg, frontend]
models: [sonnet, opus, gpt-6, gemini-3, glm-5]
version: 1.1.0
created: 2026-09-29
updated: 2026-12-13
author: ssrjkk
---
# Astro

Build and validate content-focused sites with the Astro 7 Content Layer. Prefer static output for content that can be rebuilt when it changes.

## When to Use

- Choose Astro for documentation, blogs, and marketing pages where HTML is the primary deliverable.
- Use an island for a focused interaction, not as a wrapper around an otherwise static page. A UI framework component needs its corresponding integration and a `client:*` directive to hydrate.
- If a route needs per-request data or authentication, choose an adapter for the target platform and opt that route out of prerendering; do not expose request-specific information in static output.

## Quick Start

Use a Node version supported by the installed Astro release. This recipe was tested with Astro 7.5.1 and Node 24.24.0. In an empty directory, install `npm install --save-exact astro@7.5.1`, then create the three files below. For normal projects, the official scaffolder is `npm create astro@latest`.

## Step-by-Step

1. Define a schema before adding content; treat every entry's ID as a route input.
2. Use the generated route on the index page as well as in `getStaticPaths()`; update redirects if published IDs change.
3. Verify the built output for both correct and invalid frontmatter before publishing.

## Examples

Save the second block as `src/content/posts/hello.md`, starting at the first frontmatter delimiter.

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

## Validation

1. Run `npm exec -- astro build`, then inspect `dist/posts/hello/index.html`: it must contain `Hello Astro` and a `<strong>` element for the Markdown emphasis. This example needs no adapter, framework integration, or client JavaScript.
2. Remove the post title; a clean build must fail with a content schema error. Restore it before committing.
3. For an interactive page, build the real route and inspect its scripts and behavior in a browser. Compare JS transfer with and without the island; choose `client:visible` only if the first interaction can wait until it enters view.

## Troubleshooting

- Missing collection: export the same key from `src/content.config.ts` that you pass to `getCollection()`; check the loader base and pattern.
- Missing dynamic route: prerendered parameterized routes need `getStaticPaths()`; the result key must match the parameter in the filename. For nested slugs, design the path and use a rest parameter if it must span multiple segments.
- Visible widget that does not respond: confirm its framework integration and hydration directive. Rendering HTML on the server is not hydration.

## References

- [Content collections](https://docs.astro.build/en/guides/content-collections/)
- [Routing](https://docs.astro.build/en/guides/routing/)
- [Islands](https://docs.astro.build/en/concepts/islands/)
- [Astro 7 upgrade guide](https://docs.astro.build/en/guides/upgrade-to/v7/)
