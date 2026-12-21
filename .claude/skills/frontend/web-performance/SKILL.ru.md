---
name: web-performance
description: "Задайте бюджеты Core Web Vitals и проверьте страницу на блокирующие скрипты, нестабильную раскладку, ошибки ленивой загрузки, предзагрузку шрифтов и вес сторонних ресурсов."
category: frontend
tags: [performance, web-vitals, lcp, inp, cls, loading, frontend, audit]
models: [sonnet, opus, gpt-6, gemini-3, glm-5]
version: 1.0.0
created: 2026-12-21
updated: 2026-12-21
language: ru
original: web-performance
author: ssrjkk
---

# Веб-производительность

> Быстро — это бюджет, а не ощущение: три числа на 75-м процентиле реальных пользователей и разметка, которая им не мешает.

## Быстрый старт
1. Сначала запишите бюджеты (см. «Примеры») и найдите реальные полевые числа страницы: p75 LCP, INP и CLS для маршрута отдельно по типам устройств.
2. Прогоните статический аудит веса по HTML страницы; почините блокирующие скрипты в `<head>`, изображения без размеров, отсутствие ленивой загрузки и предзагрузку шрифтов без `crossorigin`.
3. Работайте с той метрикой, которая не укладывается в бюджет, после релиза перемеряйте полевые данные, а лабораторные трейсы держите только как объяснение причин.

## Когда использовать
- Когда страница ощущается медленной, прыгает при загрузке или поздно реагирует на клики и ввод, а команда спорит об ощущениях вместо чисел p75.
- Когда добавляете hero-изображение, веб-шрифт, iframe, аналитику или новый сторонний скрипт.
- Когда готовите релизный гейт: бюджеты производительности на маршрут, класс устройства и тип соединения.
- Для метаданных и рендеринга под поиск используйте `frontend/vibe-seo-audit`; для веса изображений в каталогах — `frontend/catalog-photo-mapper`; для ощущения взаимодействия — `design/interface-motion`.

## Лучшие практики
- **Сначала бюджеты, потом инструменты.** Core Web Vitals (p75, мобильные и десктоп отдельно): LCP ≤ 2,5 с, INP ≤ 200 мс, CLS ≤ 0,1. Поддерживающие бюджеты: TTFB ≤ 0,8 с, передача первого экрана ≤ 500 КБ в сжатом виде, не больше трёх сторонних origin. Проходит ли страница, решают полевые данные (CrUX или свой RUM); лабораторные трейсы объясняют почему.
- **LCP обнаруживается в HTML.** Hero-изображение или заголовок должны быть в начальной разметке, а не вставляться JavaScript. Не лениво грузите LCP-изображение: помечайте его `fetchpriority="high"` и предзагружайте, только если иначе его не найти. Отдавайте современные форматы в отображаемом размере с `srcset`.
- **Резервируйте место в раскладке.** Каждое изображение, видео, iframe и рекламный слот получает `width` и `height` (или `aspect-ratio`), чтобы поздний контент не сдвигал то, что читает пользователь. Веб-шрифты — с `font-display: swap` (или `optional`) и метрически близким запасным шрифтом через `size-adjust`.
- **INP — это про уступание потока.** Держите обработчики короткими; разбивайте долгую работу на задачи и уступайте через `scheduler.yield()` или `setTimeout`, откладывайте несрочное, избегайте layout thrash в обработчиках и обновляйте интерфейс сразу при нажатии, до тяжёлых вычислений.
- **Ленивая загрузка — только ниже первого экрана.** `loading="lazy"` на изображениях и iframe, которых нет на экране при загрузке; никогда — на hero первого экрана. В длинных списках присмотритесь к `content-visibility: auto` с `contain-intrinsic-size`.
- **Откладывайте всё, что не нужно для первой отрисовки.** Скриптам в `<head>` нужен `defer`, `async` или `type="module"`; некритичный CSS выделяется или подключается через медиазапрос; аналитика и чаты грузятся после взаимодействия или простоя.
- **Считайте сторонние ресурсы.** Каждый внешний origin стоит DNS, TLS и времени главного потока. Удаляйте, откладывайте или проксируйте теги, которые не оправдывают своё место; `preconnect` — только к origin, которые реально используются рано.
- **Измеряйте, затем чините главную причину.** Один лабораторный прогон с замедлением CPU и сети плюс полевые данные до и после лучше списка догадок. Перемеряйте после каждого релиза: регрессии возвращаются молча.
- **Не меняйте доступность и приватность на скорость.** Никакого `user-scalable=no`, никаких заглушек-лоадеров поверх контента, никаких сторонних шрифтов и скриптов без проверки приватности.

## Зависимости
Для образца и лабораторных трейсов нужен современный браузер с DevTools или Lighthouse. Полевые данные берутся из Chrome UX Report или вашего RUM. Статическому аудиту нужен Python 3.10+ и никаких пакетов.

## Примеры

Бюджеты, которые записывают до работы с кодом:

```text
Core Web Vitals at the 75th percentile of real users (mobile and desktop measured separately):
LCP  <= 2.5 s    largest contentful paint: hero image, headline, video poster or background
INP  <= 200 ms   every interaction, including opening menus, typing in filters and toggling tabs
CLS  <= 0.1      unexpected layout shift across the whole visit
Supporting budgets: TTFB <= 0.8 s; transfer of the initial view <= 500 KB compressed; <= 3 third-party origins.
Field data decides pass/fail; lab traces only explain the cause.
```

Статический аудит веса: код выхода 1 перечисляет каждую находку с номером строки; чистая страница печатает `Static weight audit OK` и однострочную сводку.

```python
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlparse
import sys


class WeightAudit(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.in_head = False
        self.problems: list[str] = []
        self.origins: set[str] = set()
        self.images = 0
        self.prioritized = 0

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        a = {name: (value or "") for name, value in attrs}
        line = self.getpos()[0]
        if tag == "head":
            self.in_head = True
        for key in ("src", "href"):
            host = urlparse(a.get(key, "")).netloc
            if host and host not in ("localhost", "127.0.0.1"):
                self.origins.add(host)
        if tag == "img":
            self.images += 1
            if not (a.get("width") and a.get("height")):
                self.problems.append(f"{line}: img-dimensions add width and height to reserve layout space")
            if a.get("fetchpriority") == "high":
                self.prioritized += 1
                if a.get("loading") == "lazy":
                    self.problems.append(f"{line}: img-lcp do not lazy-load the fetchpriority=high image")
            elif a.get("loading") == "lazy":
                self.prioritized += 1
            else:
                self.problems.append(f'{line}: img-lazy add loading="lazy" or mark the LCP image fetchpriority="high"')
        elif tag == "script" and self.in_head and a.get("src"):
            if not ({"defer", "async"} & a.keys()) and a.get("type") != "module":
                self.problems.append(f'{line}: blocking-script add defer, async or type="module" to the head script {a["src"]}')
        elif tag == "iframe" and a.get("loading") != "lazy":
            self.problems.append(f'{line}: iframe-lazy add loading="lazy" to the iframe')
        elif tag == "link":
            rel = a.get("rel", "").lower()
            if rel == "preload" and a.get("as") == "font" and "crossorigin" not in a:
                self.problems.append(f"{line}: font-preload-cors add crossorigin to the font preload")
            if rel == "preload" and a.get("as") == "image" and not a.get("fetchpriority"):
                self.problems.append(f'{line}: preload-image add fetchpriority="high" to the LCP image preload')

    def handle_endtag(self, tag: str) -> None:
        if tag == "head":
            self.in_head = False


if __name__ == "__main__":
    page = WeightAudit()
    page.feed(Path(sys.argv[1]).read_text(encoding="utf-8"))
    page.close()
    print("\n".join(page.problems) if page.problems else "Static weight audit OK")
    print(f"images: {page.images}, lazy or LCP-prioritized: {page.prioritized}, third-party origins: {len(page.origins)}")
    raise SystemExit(1 if page.problems else 0)
```

Страница, проходящая статический аудит: сохраните как `index.html` и `app.js` рядом. Hero-изображение приоритезировано, второе — ленивое, iframe ленивый, а единственный скрипт в `<head>` отложен.

```html
<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Field notes: web performance specimen</title>
<link rel="preload" as="image" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='640' height='360'%3E%3Crect width='640' height='360' fill='%231b4fd8'/%3E%3C/svg%3E" fetchpriority="high">
<script src="app.js" defer></script>
<style>
  *, *::before, *::after { box-sizing: border-box; }
  body { margin: 0; font: 1rem/1.55 system-ui, sans-serif; color: #16202c; background: #f5f7fa; }
  main { max-inline-size: 42rem; margin-inline: auto; padding: 1rem; }
  h1 { font-size: 1.6rem; line-height: 1.2; }
  img { max-inline-size: 100%; height: auto; border-radius: .5rem; display: block; }
  iframe { inline-size: 100%; block-size: 4rem; border: 1px solid #77839a; border-radius: .5rem; background: #fff; }
  #status { min-block-size: 1.5rem; color: #3d4a5c; }
</style>
</head>
<body>
<main>
  <h1>Tide gauge field notes</h1>
  <img src="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='640' height='360'%3E%3Crect width='640' height='360' fill='%231b4fd8'/%3E%3C/svg%3E" alt="Tide gauge station at the north pier" width="640" height="360" fetchpriority="high" decoding="async">
  <p>The station logs water level every ten minutes. The first chart below is the only image on the first screen, so it is marked as the likely LCP element instead of being lazy-loaded.</p>
  <img src="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='640' height='320'%3E%3Crect width='640' height='320' fill='%23116944'/%3E%3C/svg%3E" alt="Hourly water level chart" width="640" height="320" loading="lazy" decoding="async">
  <p>Below-the-fold media waits for the browser to reach it and already carries its final dimensions, so late loading does not shift the layout.</p>
  <iframe loading="lazy" title="Embedded field note" srcdoc="<p>Embedded note: the gauge was serviced on 21 December.</p>"></iframe>
  <p id="status" role="status"></p>
</main>
</body>
</html>
```

`app.js`: отложенный скрипт доказывает, что скрипты в `<head>` выполняются после разбора и не блокируют первую отрисовку.

```js
const status = document.querySelector("#status");
if (status) status.textContent = "Deferred script loaded after the page was parsed.";
```

Чего статический аудит не видит — проверьте это до того, как называть страницу быстрой:

```text
1. Field data: p75 LCP, INP and CLS for the route, split by mobile and desktop, from CrUX or your RUM.
2. LCP: the hero is in the HTML, sized to its slot, served in a modern format; preload only what is not discoverable.
3. INP: long tasks on click or keydown; yield with scheduler.yield() or setTimeout and update the UI before heavy work.
4. CLS: images, video, ads and embeds reserve space; nothing is inserted above content the user is reading.
5. Fonts: system fonts first; self-hosted subsets with font-display and a metric-matched fallback.
6. Third parties: every external origin costs DNS, TLS and main-thread time; remove, defer or proxy what does not earn its place.
```

## По шагам
1. Запишите маршрут, его шаблон, классы устройств и текущие p75 LCP, INP и CLS из полевых данных.
2. Прогоните статический аудит по HTML, отданному сервером; почините все находки до работы со сборщиками и кэшами.
3. Найдите LCP-элемент в DevTools (панель Performance или бейдж LCP); убедитесь, что он в HTML, не ленивый и отдаётся в нужном размере и формате.
4. Профилируйте взаимодействия с замедлением CPU в 4×; сокращайте обработчики, уступайте поток на долгой работе, откладывайте несрочные скрипты и переносите аналитику после загрузки.
5. Посмотрите перезагрузку с подсветкой сдвигов раскладки; зарезервируйте место для каждого позднего элемента и почините шрифты через `font-display` и метрики запасного шрифта.
6. Выпишите каждый сторонний origin с его байтами и временем главного потока; удалите, отложите или проксируйте те, что не оправдывают цену.
7. Перемерьте полевые данные после релиза; держите бюджеты в CI или на дашборде и считайте регрессии багами.

## Валидация
- Статический аудит завершается с кодом 0 на образце и `Static weight audit OK`, а с кодом 1 и номером строки — на скрипте в `<head>` без `defer`/`async`, изображении без размеров, изображении без lazy и без приоритета LCP, LCP-изображении с lazy, iframe без `loading="lazy"`, предзагрузке шрифта без `crossorigin` или предзагрузке изображения без `fetchpriority`.
- Образец загружается в браузере: отложенный скрипт выставляет текст статуса, hero-изображение видно сразу, второе изображение и iframe грузятся лениво.
- Полевые числа маршрута записаны рядом с бюджетами и сравниваются после релиза; лабораторные числа приводятся только как причины, а не как доказательство прохождения.
- Пройденный статический аудит — не гарантия производительности: он проверяет только шаблоны разметки и не измеряет сеть, сервер и главный поток.

## Решение проблем
- LCP медленный, хотя hero маленький: проверьте, что он в начальном HTML, не обнаруживается поздно через CSS или JavaScript и не помечен ленивым.
- INP высокий только на одном элементе: профилируйте этот обработчик; разделите работу, уступите поток до дорогой части и сначала обновите визуальный отклик.
- CLS проявляется на медленном соединении: поздние баннеры, плашки cookie и реклама вставляются над контентом; зарезервируйте им место или рисуйте в фиксированном оверлее.
- Аудит ругается на изображение, которое намеренно грузится сразу: пометьте LCP-изображение `fetchpriority="high"` вместо добавления ленивой загрузки.
- Сторонних origin много, а находок ноль: аудит показывает origin, но не судит ценность; удаляйте или откладывайте теги по одному и перемеряйте.

## Первоисточники
- [web.dev: Core Web Vitals](https://web.dev/articles/vitals) · [LCP](https://web.dev/articles/lcp) · [INP](https://web.dev/articles/inp) · [CLS](https://web.dev/articles/cls)
- [web.dev: Optimize LCP](https://web.dev/articles/optimize-lcp) · [Optimize INP](https://web.dev/articles/optimize-inp) · [Optimize CLS](https://web.dev/articles/optimize-cls)
- [Chrome UX Report](https://developer.chrome.com/docs/crux) · [MDN: Lazy loading](https://developer.mozilla.org/en-US/docs/Web/Performance/Lazy_loading) · [MDN: fetchpriority](https://developer.mozilla.org/en-US/docs/Web/HTML/Reference/Attributes/fetchpriority)
- [MDN: rel=preload](https://developer.mozilla.org/en-US/docs/Web/HTML/Reference/Attributes/rel/preload) · [MDN: content-visibility](https://developer.mozilla.org/en-US/docs/Web/CSS/content-visibility) · [MDN: Scheduler.yield()](https://developer.mozilla.org/en-US/docs/Web/API/Scheduler/yield)
