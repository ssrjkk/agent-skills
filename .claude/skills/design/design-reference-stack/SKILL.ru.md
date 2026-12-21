---
name: design-reference-stack
description: "Маршрутизируйте дизайн-работу через галереи референсов и внешние agent-skills: что брать, что заменять и какую проверку запустить, прежде чем считать интерфейс готовым."
category: design
tags: [design, references, galleries, anti-slop, art-direction, routing, ui, checklists]
models: [sonnet, opus, gpt-6, gemini-3, glm-5]
version: 1.0.0
created: 2026-12-21
updated: 2026-12-21
language: ru
original: design-reference-stack
author: ssrjkk
---

# Маршрутизация референсов в дизайн-работе

> Галереи дают структуру и настроение; авторство начинается с того, что вы осознанно ломаете.

## Быстрый старт
1. Классифицируйте задачу: лендинг или SaaS-страница, продуктовый UI, AI-генерация, финальная полировка или обязательный анти-AI-slop проход.
2. Откройте только источники из таблицы маршрутов, по одному-два за раз, и составьте список заимствования: что берём (только структуру или поведение), что никогда не копируем, что добавляем своё.
3. Постройте результат, внесите по одной осознанной мутации на каждое заимствование, добавьте обязательные собственные элементы, затем прогоните проверки маршрута и зафиксируйте журнал.

## Когда использовать
- Когда странице или интерфейсу нужно направление, а вы хотите источники референсов с явными правилами использования вместо вдохновения без границ.
- Когда генератор выдал первый черновик и его нужно сделать своим, прежде чем считать работу готовой.
- Когда нужно выбрать между несколькими внешними дизайн-skills, линтерами и ревьюерами, не собирая их все сразу.
- Не для чистой реализации без визуальных решений. Для лонч-фильма или motion-ролика начните с `media/cinetic-studio`; для документа-передачи используйте `design/design-spec-md`.

## Лучшие практики

### Галереи: что брать, что заменять, что добавлять

| Галерея | Берём только | Никогда не копируем | Обязательное своё дополнение |
| --- | --- | --- | --- |
| [motionsites.ai](https://motionsites.ai/) | Структуру и настроение motion- или 3D-лендинга | AI-промпт целиком; сгенерированную страницу как результат | Сломать композицию руками после генерации |
| [navbar.gallery](https://www.navbar.gallery/) | Поведение реальной навигации: состояния, меню, реакцию на скролл | Внешний вид | Полностью переоформить и добавить свой микро-элемент |
| [footer.design](https://www.footer.design/) | Структуру футера | Любой визуал | Один фирменный элемент обязателен |
| [cta.gallery](https://www.cta.gallery/) | Принцип призыва к действию | Саму кнопку или блок | Полностью сменить форму, вес, hover и текст |
| [404s.design](https://404s.design/) | Идею (низкий приоритет) | Исполнение | Своё полезное исполнение в языке бренда: реальные ссылки возврата, поиск, статус |
| [unsection.com](https://www.unsection.com/) | Только раскладку — самый опасный источник | Тексты, визуал, токены, иконки и всё остальное | Заменить всё и добавить собственные блоки |
| [bentogrids.com](https://bentogrids.com/) | Принцип плиток разного размера | Ритм сетки | Сменить ритм и добавить якорную плитку |
| [60fps.design](https://60fps.design/) | Ощущение реальной микроанимации | Саму анимацию | Сменить timing и easing и добавить свои микровзаимодействия |

### Маршрут по задаче

| Задача | Сначала открыть | Затем запустить |
| --- | --- | --- |
| Лендинг / SaaS | navbar.gallery, cta.gallery, unsection.com | Taste Skill, затем `design-taste-direction` и Impeccable |
| Продуктовый UI | 60fps.design | Emil Kowalski Skills и Make Interfaces Feel Better, затем Vercel Web Design Guidelines |
| AI-генерация | motionsites.ai | Taste Skill с микшированием и переопределением (никогда не первый результат), сломать композицию руками, затем Impeccable |
| Финальная полировка | — | Make Interfaces Feel Better и Emil Kowalski Skills, затем Vercel Web Design Guidelines |
| Анти-AI-slop (всегда перед сдачей) | — | Impeccable как фильтр и ревизор плюс одна измеримая проверка из «Жёстких гейтов» |

### Базовая пятёрка

| Skill | Что даёт | Как использовать |
| --- | --- | --- |
| [Impeccable](https://github.com/pbakaus/impeccable) | 60+ проверок типичных AI-ошибок, `/critique`, `/polish` и другие команды | Как фильтр и ревизор, а не как генератор стиля |
| [Taste Skill](https://github.com/Leonxlnx/taste-skill) | Art direction, цвета, шрифты, реальные фото и проверка в браузере | Силён для лендингов; микшируйте результаты и переопределяйте под бренд, не берите первую выдачу |
| [Emil Kowalski Skills](https://github.com/emilkowalski/skills) | Motion, easing, `transform-origin`, прерываемые анимации, детали взаимодействия | Берите принципы, не копируйте конкретные анимации |
| [Make Interfaces Feel Better](https://github.com/jakubkrehel/make-interfaces-feel-better) | 19 принципов полировки: концентрические радиусы, оптическое выравнивание, тени, зоны попадания, табличные цифры | Финальный слой, который делает интерфейс премиальным |
| [Vercel Web Design Guidelines](https://github.com/vercel-labs/agent-skills) | 100+ правил аудита доступности, фокуса, форм, motion и производительности | Последний аудит перед релизом; папка skill `web-design-guidelines` |

### Расширенный набор: выбор по дисциплине

| Skill | Что даёт | Когда брать |
| --- | --- | --- |
| [UI UX Pro Max](https://github.com/nextlevelbuilder/ui-ux-pro-max-skill) | Поисковая база стилей, палитр, пар шрифтов и UX-правил | Направление нужно быстро |
| [Hallmark](https://github.com/Nutlope/hallmark) | Анти-slop skill для лендингов и маркетинговых страниц: темы и проверка рендера | Страница должна перестать выглядеть AI-сгенерированной |
| [jakubkrehel/skills](https://github.com/jakubkrehel/skills) | better-ui, better-typography, better-colors, better-layout, better-accessibility, better-writing и review | Более широкая полировка по дисциплинам |
| [frontend-agent-skills](https://github.com/hueyexe/frontend-agent-skills) | Девять skills: визуальная композиция, дизайн-системы, формы, доступность, UX-тексты, паттерны взаимодействия | Нужно системное мышление, а не один герой-блок |
| [wondelai/skills](https://github.com/wondelai/skills) | Refactoring UI, Web Typography (Jason Santa Maria), UX Heuristics (Нильсен и Круг), ios-hig-design для нативного iOS | Улучшение существующего UI, типографики или аудит удобства |
| [ibelick/skills](https://github.com/ibelick/skills) | baseline-ui, fixing-motion-performance, create-design-md, improve-ui, extract-taste (`ibelick/ui-skills` — это CLI и сайт) | Задокументировать систему или вытащить вкус с живого сайта |
| [taylorwinfield/ux-ui-skills](https://github.com/taylorwinfield/ux-ui-skills) | Десять skills: grounding, проектирование состояний вместо экранов, визуальная иерархия, interaction craft, анти-slop аудит | Агент начинает выдумывать токены или забывать состояния |
| [Ochrelle](https://github.com/izynu/ochrelle) | Один мастер и 27 специалистов по стилям с WCAG-ограничителями | Нужен ярко выраженный art direction |

### Жёсткие гейты: что проверяет результат, а не советует

| Skill | Что измеряет | Когда брать |
| --- | --- | --- |
| [ux-ui-agent-skills](https://github.com/plugin87/ux-ui-agent-skills) | 52 объективных гейта (многие открывают реальный браузер), DTCG-токены, WCAG 2.2 AA–AAA, 26 skills | Код дизайн-системы должен доказать себя до merge |
| [accessibility-agents](https://github.com/Community-Access/accessibility-agents) | Ревью WCAG 2.2 AA, edit gate для user-facing файлов, сканеры | Доступность должна быть принудительным процессом |
| [unslop](https://github.com/avivgerz-hue/unslop) | UI-линтер: 72 правила, оценка, план рефакторинга, CLI, MCP-сервер и skill | Нужна цифра «до/после» для качества UI |
| [color-expert](https://github.com/meodai/skill.color-expert) | Цветовую науку: цветовые пространства, APCA и WCAG, палитры, смешение пигментов | Палитры, контраст и тёмная тема (CC-BY-4.0) |
| [dejank](https://github.com/gbasin/dejank) | Визуальный jank в React: 18 анти-паттернов плюс сценарии Playwright и DevTools | Что-то мигает, прыгает или мерцает |
| [tinte](https://github.com/Railly/tinte) · [extract-design-system](https://github.com/arvindrk/extract-design-system) | Компиляция дизайн-системы в agent-plugin с линтом токенов; извлечение токенов с публичного сайта | Своя дизайн-система или вытаскивание вкуса из референса |

### Motion, 3D и процесс

| Skill | Что даёт | Когда брать |
| --- | --- | --- |
| [motion-skills](https://github.com/iart-ai/motion-skills) · [motion-design-skills](https://github.com/iart-ai/motion-design-skills) | 56 motion- и animation-skills в 19 паках; основы движения и движки | Кинетическая типографика, data-viz, Reels, WebGL, Manim |
| [claude-remotion-skill](https://github.com/haidrrrry/claude-remotion-skill) | Motion-графика и видеомонтаж на Remotion | Существующие Remotion-проекты |
| [video-shotcraft](https://github.com/Vincentwei1021/video-shotcraft) · [open-3d-skills](https://github.com/Moh4696/open-3d-skills) · [explainer-video](https://github.com/doorlessai/explainer-video) | Рецепты и превью кадров для Remotion; 3D- и scroll-сцены с записью 60 fps; детерминированные explainer-шаблоны на Three.js | Промо-ролики, 3D-сцены лендингов, explainer’ы |
| [gstack](https://github.com/garrytan/gstack) · [ponytail](https://github.com/DietrichGebert/ponytail) · [planning-with-files](https://github.com/OthmanAdi/planning-with-files) | Ревью с доказательствами и защита от разрушительных команд; борьба с переусложнением; план-файлы против дрейфа контекста | Процесс вокруг интерфейса, а не пиксели |

### Минимальный рабочий набор 2026

1. Состояния: [ui-states](https://github.com/mrigankad/ui-states) или `ux-states-audit` внутри [meridian](https://github.com/markmdev/meridian) — загрузка, пустота, ошибка, офлайн и длинный контент.
2. Формы: `building-forms` внутри [ai-design-components](https://github.com/ancoleman/ai-design-components) — валидация, WCAG, мастера.
3. Типографика: `better-typography` в [jakubkrehel/skills](https://github.com/jakubkrehel/skills) или `typography-scale-builder` в [OneWave-AI/claude-skills](https://github.com/OneWave-AI/claude-skills).
4. Компоненты: skill `shadcn` внутри [shadcn-ui/ui](https://github.com/shadcn-ui/ui) или [design-systems-to-agent-skills](https://github.com/vercel-labs/design-systems-to-agent-skills) для своей системы.
5. Финальный фильтр: Impeccable или Vercel Web Design Guidelines — последняя проверка, а не первая идея.

### Правила использования

- Берите структуру и настроение, но никогда — тексты, CSS, изображения, иконки или целые промпты: галерея — источник паттернов, а не ассетов.
- После любой генерации ломайте композицию руками: меняйте ритм сетки, порядок секций, шкалу шрифта или timing анимации.
- Каждое заимствование получает строку в журнале: источник, что взято, что заменено, какой собственный элемент добавлен и какие проверки запущены.
- Внешние skills — это референсы, а не встроенные зависимости. Лицензии и качество принадлежат их авторам; проверяйте репозиторий, прежде чем что-то ставить.
- Не более одного генератора и одного ревьюера на этап: пять skills одновременно дают шум, а не вкус.

## По шагам
1. Классифицируйте задачу и выберите одну строку маршрута; откройте не более двух галерей и запишите их URL и дату обращения.
2. Заполните бриф из раздела «Примеры»: borrow, replace, собственные добавления, проверки.
3. Переведите каждое заимствование в структурное или поведенческое решение и мутируйте его (например, превратите bento-ритм в асимметричную сетку с одной якорной плиткой).
4. Добавьте обязательные собственные элементы: микро-элемент в навигации, фирменный элемент в футере, свои блоки сверх заимствованной раскладки, якорную плитку, свои микровзаимодействия.
5. Замените все исходные тексты, медиа и токены; если что-то узнаётся из источника — уберите.
6. Прогоните проверки маршрута по порядку: анти-slop фильтр, слой полировки, затем измеримый гейт; сохраняйте вывод команд, а не впечатления.
7. Проверьте отрендеренную страницу на 320 px и на десктопной ширине: видимый фокус с клавиатуры, уважение к reduced motion.
8. Зафиксируйте журнал и оставшиеся пробелы; сдавайте работу только с полным журналом.

## Примеры

Бриф референсов (заполните до открытия редактора кода):

```text
task: landing / SaaS
borrow:
  - navbar.gallery -> mobile drawer closes on route change, focus returns to the trigger
  - bentogrids.com -> unequal tile sizes for feature proof
replace: all colours, logo, type scale, illustrations, copy, CTA wording
own:
  - navbar: scroll-progress hairline under the header
  - bento: anchor tile with the live product metric
  - cta: two-step action with an inline confirmation state
checkers: impeccable /critique, unslop, vercel web-design-guidelines
evidence: 320 px and 1440 px renders, keyboard pass, known gaps
```

Файл журнала `ledger.txt` для проверки ниже:

```text
borrow: navbar.gallery -> drawer behaviour; bentogrids.com -> unequal tile sizes
replace: colours, logo, type scale, illustrations, copy, CTA wording
own: scroll-progress hairline; anchor tile with the live metric; two-step CTA
checkers: impeccable /critique; unslop; vercel web-design-guidelines; 320/1440 renders
```

Проверка без зависимостей, что журнал заполнен до ревью:

```python
from pathlib import Path
import sys

REQUIRED = ("borrow", "replace", "own", "checkers")


def check_ledger(path: Path) -> list[str]:
    problems = []
    lines = path.read_text(encoding="utf-8").splitlines()
    for field in REQUIRED:
        value = next((line.split(":", 1)[1].strip() for line in lines if line.strip().lower().startswith(field + ":")), "")
        if not value:
            problems.append(f"missing or empty: {field}")
    return problems


if __name__ == "__main__":
    issues = check_ledger(Path(sys.argv[1]))
    print("\n".join(issues) if issues else "Ledger OK")
    raise SystemExit(1 if issues else 0)
```

Компактная запись маршрута, когда в одном проекте несколько страниц:

```json
{
  "task": "landing-saas",
  "galleries": ["navbar.gallery", "cta.gallery", "unsection.com"],
  "mutations": ["unsection layout -> split hero with proof in the first screen"],
  "own_elements": ["scroll-progress hairline", "anchor bento tile", "two-step CTA"],
  "checkers": ["impeccable", "unslop", "vercel-web-design-guidelines"],
  "verified": "2026-12-21"
}
```

## Валидация
- В результате не осталось исходных текстов, изображений, иконок, CSS, промптов или кода из галереи или внешнего skill; каждое заимствование есть в журнале.
- У каждого заимствования есть хотя бы одна структурная мутация, а все обязательные собственные элементы из таблицы галерей присутствуют.
- Журнал проходит проверку выше, а проверки маршрута реально запущены с сохранённым выводом; впечатления доказательством не считаются.
- Отрендеренная страница помещается в 320 px и десктопную ширину без горизонтальной прокрутки; фокус с клавиатуры виден; контраст и настройки движения проверены.
- Каждая внешняя ссылка, использованная в работе, открыта в день использования; непроверенные сторонние skills упомянуты по названию без URL.
- Известные пробелы записаны явно, а не спрятаны за утверждением об уверенности.

## Решение проблем
- Результат всё ещё похож на референс: удалите его самую узнаваемую черту (раскладку hero, ритм плиток, форму CTA) и пересоберите эту часть из собственного контента продукта.
- Пять skills противоречат друг другу: оставьте один генератор и одного ревьюера на этап и решайте конфликт измеримым гейтом, а не голосованием.
- Галерея или репозиторий недоступны либо изменились: отметьте дату обращения и опишите паттерн словами; не вставляйте архивные скриншоты в проект.
- Страница проходит линтер, но выглядит плоско: вернитесь к таблице галерей, добавьте одно собственное микровзаимодействие или более сильный якорный элемент и перезапустите затронутые проверки.
- Skill просит установки, а нужны только его идеи: прочитайте публичное описание, сошлитесь на него в журнале и не устанавливайте то, что не проверили.

## Источники
Ссылки на галереи и skills проверены 21.12.2026. Восемь галерей: [motionsites.ai](https://motionsites.ai/), [navbar.gallery](https://www.navbar.gallery/), [footer.design](https://www.footer.design/), [cta.gallery](https://www.cta.gallery/), [404s.design](https://404s.design/), [unsection.com](https://www.unsection.com/), [bentogrids.com](https://bentogrids.com/), [60fps.design](https://60fps.design/). Внешние skills перечислены только для ориентира и не входят в состав этой библиотеки.
