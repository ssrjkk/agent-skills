---
name: vibe-seo-audit
description: "Audits initial HTML, indexability signals, Open Graph and local performance workflows without promising search indexing or ranking."
category: frontend
tags: [seo, ssr, nextjs, astro, pagespeed, open-graph, mcp, frontend]
models: [sonnet, opus, gpt-6, gemini-3, glm-5]
version: 1.0.0
created: 2026-10-28
updated: 2026-10-28
language: ru
original: vibe-seo-audit
author: ssrjkk
---
# Website SEO, Rendering & Performance Audit

## Когда использовать

Используйте для разрешённого сайта, если в исходном HTML мало контента, метаданные слабые или превью ссылки выглядит не так. Клиентский рендер не означает автоматически, что страницу не индексируют. Сначала сравните исходный ответ и результат рендера, а затем решите, нужен ли пререндер или SSR.

## Быстрый старт

Сохраните пример как `audit.py`. Он читает локальный HTML и не ходит в сеть. Создайте рядом тестовый файл.

```bash
cat > page.html <<'HTML'
<!doctype html>
<html lang="en">
<head>
  <title>Workshop guide</title>
  <meta content="Lessons for a local workshop" name="description">
  <meta content="https://example.com/share.png" property="og:image">
</head>
<body><main><h1>Workshop guide</h1><p>Learn the workshop workflow.</p></main></body>
</html>
HTML
```

## Примеры

<!-- catalog-quality-smoke -->
```python
import sys
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit


class Page(HTMLParser):
    def __init__(self):
        super().__init__()
        self.title = []
        self.main = []
        self.description = []
        self.images = []
        self.in_title = self.in_main = False
        self.ignored = []

    def handle_starttag(self, tag, attrs):
        if tag in {"template", "script", "style"}:
            self.ignored.append(tag)
            return
        if self.ignored:
            return
        fields = dict(attrs)
        self.in_title |= tag == "title"
        self.in_main |= tag == "main"
        if tag == "meta":
            content = (fields.get("content") or "").strip()
            if (fields.get("name") or "").lower() == "description":
                self.description.append(content)
            if fields.get("property") == "og:image":
                self.images.append(content)

    def handle_endtag(self, tag):
        if self.ignored:
            if tag == self.ignored[-1]:
                self.ignored.pop()
            return
        if tag == "title":
            self.in_title = False
        if tag == "main":
            self.in_main = False

    def handle_data(self, data):
        if self.ignored:
            return
        if self.in_title and data.strip():
            self.title.append(data)
        if self.in_main and data.strip():
            self.main.append(data)


def audit(html: str) -> list[str]:
    page = Page()
    page.feed(html)
    page.close()
    checks = [
        (bool(page.title), "missing title text"),
        (bool(page.main), "missing main text in initial HTML"),
        (len(page.description) == 1 and bool(page.description[0]), "expected one nonempty description"),
    ]
    try:
        image = urlsplit(page.images[0]) if page.images else urlsplit("")
        has_image = image.scheme == "https" and bool(image.hostname)
    except ValueError:
        has_image = False
    checks.append((has_image, "first og:image must be an absolute HTTPS URL"))
    return [message for passed, message in checks if not passed]


if __name__ == "__main__":
    issues = audit(Path(sys.argv[1]).read_text(encoding="utf-8"))
    print("\n".join(issues) if issues else "OK")
    raise SystemExit(bool(issues))
```

```bash
python audit.py page.html
```

## Пошаговая проверка

1. Сравните исходный HTML отдельных маршрутов с результатом рендера. Для разрешённого деплоя запишите итоговый HTTP-статус, редиректы, `X-Robots-Tag` и canonical.
2. Согласуйте canonical с адресами в sitemap. Robots.txt не защищает личные данные и не заменяет noindex.
3. Проверяйте реальные превью отдельно: опубликуйте доступную картинку, задайте Open Graph title, type, image, URL и альтернативный текст изображения. Площадки могут кэшировать превью или показывать другое.
4. Сравнивайте лабораторные замеры в одинаковых условиях. Для вывода о хорошем LCP (≤ 2,5 с) используйте 75-й перцентиль полевых данных, если они доступны.

## Валидация

Хорошая страница печатает `OK`. Уберите текст из `<main>` или укажите относительный `og:image`: проверка завершится с кодом 1. При наличии сохранённых ответов проверьте каждый маршрут. Canonical, индексацию, sitemap, реальные превью и скорость проверяйте отдельно.

## Ограничения и диагностика

Этот пример эвристически проверяет корректно сформированный HTML: он не браузер, не валидатор, не CMS и не инструмент оценки ранжирования. Текст-заглушка может пройти, а страница только с изображением — нет. Проверка не гарантирует индексирование, ранжирование, превью или показатели Lighthouse и LCP. Не добавляйте preload всем изображениям и не навязывайте единый предел веса баннеров.

## Источники

- [Google JavaScript SEO](https://developers.google.com/search/docs/crawling-indexing/javascript/javascript-seo-basics)
- [Google robots.txt guidance](https://developers.google.com/search/docs/crawling-indexing/robots/intro)
- [Open Graph protocol](https://ogp.me/)
- [LCP guidance](https://web.dev/articles/lcp)
