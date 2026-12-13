# Карта 22: проверить HTML, индексацию, превью и скорость сайта

Это четыре разные проверки. Первичный HTML можно изучить локально; доступность для робота, индексацию, превью площадки и скорость у реальных пользователей нельзя доказать одним скриншотом или баллом. Аудируйте только свой сайт или доступ, на который у вас есть разрешение.

## Сравните исходный ответ и страницу в браузере

1. Сохраните исходный HTML главной страницы, вложенного маршрута и страницы ошибки. В разрешённом окружении запишите конечный URL, HTTP-статус, цепочку редиректов и заголовок X-Robots-Tag; убедитесь, что отсутствующая страница не отдаёт 200 с пустой оболочкой.
2. Без JavaScript проверьте, что документ содержит заголовок вкладки, содержательную часть и ссылки. Сравните с DOM после рендера. [Google описывает отдельный этап рендера JavaScript](https://developers.google.com/search/docs/crawling-indexing/javascript/javascript-seo-basics); SPA не обязательно неиндексируема. Если существенный контент запаздывает или пропадает, сравните статическую генерацию и SSR на одном маршруте.
3. Сверьте уникальные title и description, canonical и адреса в sitemap. Canonical указывает предпочтительную версию, а sitemap помогает обнаружить URL, но не гарантирует индексирование. [robots.txt управляет обходом](https://developers.google.com/search/docs/crawling-indexing/robots/intro), не защищает данные и не заменяет noindex.

## Превью не равно поисковой выдаче

В [Open Graph](https://ogp.me/) базовые поля включают og:title, og:type, og:image и og:url. Для внешнего превью используйте абсолютный HTTPS-адрес изображения, добавьте og:image:alt и проверяйте формат для конкретной площадки. Один размер не универсален. Метатеги проверяются по исходному HTML, а фактический вид карточки проверяется отдельно; кэширование и правила у площадок различаются.

## Практика: локальная проверка одного маршрута

Сохраните этот минимальный аудит как `audit_html.py`. Передайте локально сохранённый HTML и ожидаемый canonical. Скрипт не обращается к сети и проверяет три вещи: непустой title, один canonical с ожидаемым значением, абсолютный HTTPS-адрес первого og:image.

```python
import sys
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit


class HeadAudit(HTMLParser):
    def __init__(self):
        super().__init__()
        self.in_head = False
        self.in_title = False
        self.title = []
        self.canonical = []
        self.images = []

    def handle_starttag(self, tag, attrs):
        if tag == "head":
            self.in_head = True
        if not self.in_head:
            return
        data = dict(attrs)
        if tag == "title":
            self.in_title = True
        if tag == "link" and "canonical" in (data.get("rel") or "").lower().split():
            self.canonical.append((data.get("href") or "").strip())
        if tag == "meta" and data.get("property") == "og:image":
            self.images.append((data.get("content") or "").strip())

    def handle_endtag(self, tag):
        if tag == "title":
            self.in_title = False
        if tag == "head":
            self.in_head = self.in_title = False

    def handle_data(self, data):
        if self.in_head and self.in_title:
            self.title.append(data)


def audit(html, expected):
    page = HeadAudit()
    page.feed(html)
    page.close()
    issues = []
    if not "".join(page.title).strip():
        issues.append("empty title")
    if page.canonical != [expected]:
        issues.append("expected one matching canonical")
    try:
        image = urlsplit(page.images[0] if page.images else "")
        valid = image.scheme == "https" and bool(image.hostname)
    except ValueError:
        valid = False
    if not valid:
        issues.append("expected absolute HTTPS og:image")
    return issues


if __name__ == "__main__":
    issues = audit(Path(sys.argv[1]).read_text(encoding="utf-8"), sys.argv[2])
    print("\n".join(issues) if issues else "OK")
    raise SystemExit(bool(issues))
```

Сохраните как `page.html`:

```html
<!doctype html>
<html lang="ru">
<head>
  <meta charset="utf-8">
  <title>Учебный каталог</title>
  <link href="https://example.com/catalog/" rel="canonical">
  <meta content="https://example.com/photo.jpg" property="og:image">
</head>
<body><main><h1>Учебный каталог</h1><p>Карточки местной мастерской.</p></main></body>
</html>
```

```bash
python audit_html.py page.html https://example.com/catalog/
```

Ожидаемый результат: `OK`. Замените адрес og:image на `/photo.jpg`: проверка должна завершиться с кодом 1. Добавьте второй canonical и ожидайте отдельного сообщения. Этот небольшой парсер рассчитан на простую корректную разметку, не проверяет весь документ, достижимость адресов, полноту Open Graph, ответы робота или индексацию. Для расширенного локального контроля используйте [скилл SEO-аудита](https://ssrjkk.github.io/agent-skills/skills/vibe-seo-audit.html).

## Скорость и каталог: приложите данные, а не обещание

- Сравните несколько лабораторных трейсов до и после на одном устройстве, одном профиле сети и одинаковых данных. Явно разделите лабораторные и полевые данные: [Core Web Vitals](https://web.dev/articles/vitals) оцениваются по 75-му перцентилю полевых наблюдений, когда они есть. Ориентиры «хорошо»: LCP ≤ 2,5 с и CLS ≤ 0,1; это не обещания для каждого сеанса.
- Найдите конкретный источник сдвига. Укажите размеры изображений, проверьте загрузку шрифтов и баннеров, не скрывайте переполнение всей страницы. Длина, формат и бюджет изображения зависят от роли. Смотрите [разбор CLS](https://web.dev/articles/optimize-cls) и [проверку геометрии витрины](https://ssrjkk.github.io/agent-skills/skills/vibe-shop-normalizer.html).
- Для каталога проверьте соответствие фото артикулу и варианту товара. Точный хеш ловит копию байтов, но не распознаёт модель, лицензию и перекодированную копию. Для этого нужны [аудит каталога и ручная сверка](https://ssrjkk.github.io/agent-skills/skills/catalog-photo-mapper.html).

**Зачёт:** приложены сохранённые ответы двух маршрутов, результаты положительной и отрицательной проверок HTML, один сопоставимый набор трейсов и список выводов, которые этими данными не подтверждены.
