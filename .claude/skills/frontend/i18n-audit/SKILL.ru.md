---
name: i18n-audit
description: "Проверяйте каталоги локализации на совпадение ключей между языками, несовпадения плейсхолдеров и категорий множественного числа, ошибки формы плюрализации и лишние ключи до выхода переводов."
category: frontend
tags: [i18n, l10n, localization, translations, pluralization, catalog, audit, frontend]
models: [sonnet, opus, gpt-6, gemini-3, glm-5]
version: 1.0.0
created: 2026-12-21
updated: 2026-12-21
language: ru
original: i18n-audit
author: ssrjkk
---

# Аудит каталогов локализации

> Пропавший перевод показывает английский, несовпавший плейсхолдер показывает клиенту `{count}`, а пропущенная форма множественного числа показывает «5 товар». Линтер ловит все три до релиза.

## Быстрый старт
1. Экспортируйте каталог сообщений каждого языка в JSON (`en.json`, `ru.json`, …); первый файл — базовый язык, с которым сравнивается всё остальное.
2. Запустите `python i18n_lint.py en.json ru.json` и исправьте каждую находку: пропавшие и лишние ключи, несовпадения плейсхолдеров, ошибки формы плюрализации и категорий.
3. Повторяйте, пока вывод не станет `Catalogs OK`, затем проверьте отрисованный интерфейс на расширение текста, письмо справа налево и locale-зависимые числа и даты.

## Когда использовать
- Перед выпуском нового языка, нового экрана или переименования ключа в продукте с несколькими каталогами локалей.
- Когда строки множественного числа скопированы из английского и ломаются в русском, польском или арабском.
- Когда релиз поменял `{count}` на `{total}` только в одной локали или ключ удалили из базового каталога, а в остальных он остался.
- Для тона и голоса текста смотрите `communications/humanize-copy-pro`; для типографики смешанных письменностей — `design/typography-scale`.

## Лучшие практики
- **Одинаковые ключи в каждой локали.** Базовый каталог — это контракт: каждый ключ есть в каждой локали, и каждый ключ локали есть в базовой. Запускайте линтер в CI; пропавший ключ должен валить сборку, а не молча подставлять fallback.
- **Плейсхолдеры — часть контракта.** `{count}` в английском обязан быть `{count}` в каждом переводе — те же имена, тот же набор. Никогда не переименовывайте плейсхолдер в переводе и не собирайте предложения склейкой переведённых фрагментов; используйте целые сообщения с именованными плейсхолдерами.
- **Множественное число по CLDR, а не по английскому.** Английскому нужны `one` и `other`; русскому — `one`, `few`, `many`, `other`; арабскому — `zero`, `one`, `two`, `few`, `many`, `other`. Во время выполнения выбирайте категорию через `Intl.PluralRules` (или ICU MessageFormat), а не через `count === 1 ? a : b`.
- **Не смешивайте объекты множественного числа и обычные строки.** Ключ — либо объект множественного числа во всех локалях, либо обычная строка во всех локалях; смешение форм ломает рантайм-форматтер.
- **Форматируйте числа, даты и валюту по локали.** Используйте `Intl.NumberFormat`, `Intl.DateTimeFormat` и `Intl.RelativeTimeFormat` с активной локалью; никогда не хардкодьте `1,234.50` или `MM/DD/YYYY` в сообщении.
- **Проектируйте под расширение и направление.** Переведённый текст обычно на 30–40 % длиннее английского (немецкий, русский, финский); избегайте фиксированной ширины кнопок и однострочных подписей. Используйте логические CSS-свойства (`margin-inline-start`, `padding-inline-end`, `text-align: start`), чтобы RTL-локали зеркалились без второго файла стилей, и ставьте `dir="rtl"` и `lang` на страницу.
- **Держите текст вне картинок и кода.** Пользовательские строки живут в каталогах, а не в компонентах или скриншотах; давайте переводчикам контекст (скриншот, лимит символов, заметку о тоне) для каждого ключа.
- **Псевдолокализация до настоящих переводов.** Псевдолокаль вроде `[!! Šéŕṽíçé ñööţ !!]` за один проход показывает обрезание, пропавшие ключи и захардкоженные строки; затем проверьте настоящую RTL-локаль.
- **Тестируйте на реальных числах.** Проверьте 0, 1, 2, 5, 11, 21 и 101 в каждой локали — это границы категорий, которых английский никогда не показывает.

## Зависимости
Для линтера нужен Python 3.10+ и никаких пакетов. Для проверки отрисованного интерфейса с реальными локалями нужен браузер.

## Примеры

Базовый каталог `en.json` (вложенные пространства имён разворачиваются; словарь только из категорий множественного числа остаётся объектом множественного числа):

```json
{
  "nav": {"inbox": "Inbox", "settings": "Settings"},
  "search": {"placeholder": "Search messages"},
  "cart": {
    "title": "Your cart",
    "items": {"one": "{count} item", "other": "{count} items"},
    "checkout": "Checkout ({count})"
  },
  "files": {"selected": {"one": "{count} file selected", "other": "{count} files selected"}}
}
```

Русский каталог с пятью типичными дефектами (`ru.json`):

```json
{
  "nav": {"inbox": "Входящие", "settings": "Настройки"},
  "cart": {
    "title": "Ваша корзина",
    "items": {"one": "{count} товар", "few": "{count} товара", "other": "{count} товара"},
    "checkout": "Оформить",
    "promo": "Промокод"
  },
  "files": {"selected": "Выбрано файлов: {count}"}
}
```

Линтер: код выхода 1 перечисляет каждую находку; чистая пара печатает `Catalogs OK`.

```python
import json
import re
import sys
from pathlib import Path

PLURAL = {"zero", "one", "two", "few", "many", "other"}
REQUIRED = {
    "en": {"one", "other"},
    "ru": {"one", "few", "many", "other"},
    "ar": {"zero", "one", "two", "few", "many", "other"},
}
PLACEHOLDER = re.compile(r"\{([A-Za-z_][A-Za-z0-9_]*)\}")


def flatten(node: dict, prefix: str = "") -> dict[str, object]:
    """Flatten nested namespaces; a dict made only of CLDR plural categories stays a plural object."""
    out: dict[str, object] = {}
    for key, value in node.items():
        path = f"{prefix}.{key}" if prefix else key
        if isinstance(value, dict) and value and set(value) <= PLURAL:
            out[path] = value
        elif isinstance(value, dict):
            out.update(flatten(value, path))
        else:
            out[path] = value
    return out


def placeholders(value: object) -> set[str]:
    if isinstance(value, dict):
        return set().union(*(placeholders(item) for item in value.values()))
    return set(PLACEHOLDER.findall(str(value)))


def show(names: set[str]) -> str:
    return "{" + ", ".join(sorted(names)) + "}" if names else "no placeholders"


def audit(catalogs: dict[str, dict], base: str = "en") -> list[str]:
    problems: list[str] = []
    flat = {locale: flatten(catalog) for locale, catalog in catalogs.items()}
    reference = flat[base]
    for locale, messages in sorted(flat.items()):
        if locale == base:
            continue
        for key in sorted(set(reference) - set(messages)):
            problems.append(f"{locale}: missing-key {key}")
        for key in sorted(set(messages) - set(reference)):
            problems.append(f"{locale}: extra-key {key}")
        for key in sorted(set(reference) & set(messages)):
            expected, actual = reference[key], messages[key]
            if isinstance(expected, dict) != isinstance(actual, dict):
                problems.append(f"{locale}: plural-shape {key} is a plural object in {base} but not in {locale}")
            elif placeholders(expected) != placeholders(actual):
                problems.append(
                    f"{locale}: placeholder-mismatch {key}: {locale} uses {show(placeholders(actual))}, {base} uses {show(placeholders(expected))}"
                )
    for locale, messages in sorted(flat.items()):
        required = REQUIRED.get(locale)
        if required is None:
            continue
        for key, value in sorted(messages.items()):
            if not isinstance(value, dict):
                continue
            missing, extra = required - set(value), set(value) - required
            if missing:
                problems.append(f"{locale}: plural-categories {key} is missing {', '.join(sorted(missing))}")
            if extra:
                problems.append(f"{locale}: plural-categories {key} has categories not used by {locale}: {', '.join(sorted(extra))}")
    return problems


if __name__ == "__main__":
    catalogs = {Path(name).stem: json.loads(Path(name).read_text(encoding="utf-8")) for name in sys.argv[1:]}
    problems = audit(catalogs, base="en")
    print("\n".join(problems) if problems else "Catalogs OK")
    raise SystemExit(1 if problems else 0)
```

Что печатает линтер для двух файлов выше и исправленный русский каталог (`ru.json`), который проходит:

```text
ru: missing-key search.placeholder
ru: extra-key cart.promo
ru: placeholder-mismatch cart.checkout: ru uses no placeholders, en uses {count}
ru: plural-shape files.selected is a plural object in en but not in ru
ru: plural-categories cart.items is missing many

Fixed ru.json:
{
  "nav": {"inbox": "Входящие", "settings": "Настройки"},
  "search": {"placeholder": "Поиск по сообщениям"},
  "cart": {
    "title": "Ваша корзина",
    "items": {"one": "{count} товар", "few": "{count} товара", "many": "{count} товаров", "other": "{count} товара"},
    "checkout": "Оформить ({count})"
  },
  "files": {"selected": {"one": "Выбран {count} файл", "few": "Выбрано {count} файла", "many": "Выбрано {count} файлов", "other": "Выбрано {count} файла"}}
}
Second run: Catalogs OK
```

## По шагам
1. Экспортируйте каждый каталог локали в JSON с одинаковой структурой; держите один источник правды (репозиторий, а не копию в таблице).
2. Запустите линтер, первым указав базовую локаль: `python i18n_lint.py en.json ru.json ar.json`.
3. Пропавшие ключи исправьте переводом базового сообщения с учётом контекста; лишние — удалите устаревшие записи или верните их в базовый каталог.
4. Несовпадения плейсхолдеров исправьте копированием имён из базового сообщения; ошибки формы — переводом обычной строки в полноценный объект множественного числа и наоборот.
5. Добавьте все категории CLDR, нужные локали, и проверьте, что рантайм-форматтер использует `Intl.PluralRules` или ICU, а не `if` по `count`.
6. Поищите захардкоженные строки в UI, затем включите псевдолокаль и проверьте расширение, обрезание и раскладку справа налево на реальных числах (0, 1, 2, 5, 21, 101).
7. Поставьте линтер в CI, чтобы изменение каталога без синхронного обновления локали валило сборку.

## Валидация
- `python i18n_lint.py en.json ru.json` завершается с кодом 1 на дефектной паре и ровно пятью находками: пропавший ключ `search.placeholder`, лишний ключ `cart.promo`, несовпадение плейсхолдера в `cart.checkout`, ошибка формы множественного числа в `files.selected` и пропущенная категория `many` у `cart.items`.
- С исправленным `ru.json` та же команда завершается с кодом 0 и печатает `Catalogs OK`.
- Рантайм использует `Intl.PluralRules` (или ICU) для выбора формы множественного числа и `Intl.NumberFormat`/`Intl.DateTimeFormat` для чисел и дат; числа 0, 1, 2, 5, 21 и 101 дают правильные формы в каждой локали.
- Проход с псевдолокалью не показывает обрезания в кнопках и однострочных подписях и непереведённых захардкоженных строк.
- Линтер проверяет только структуру каталогов; он не судит качество перевода, тон и контекст — ревью носителя языка остаётся отдельным шагом.

## Решение проблем
- Вложенное пространство имён вроде `{"menu": {"other": "Other"}}` читается как объект множественного числа: держите внутри пространства имён обычный строковый ключ или переименуйте его; объект множественного числа должен содержать только категории и строки.
- Локаль, которой нет в `REQUIRED`, пропускается при проверке категорий: добавьте её категории CLDR (например, `pl`: `one`, `few`, `many`, `other`; `ja`: `other`) в словарь.
- Рантайм показывает `{count}` буквально: плейсхолдер переименовали в переводе; верните базовое имя или используйте ICU MessageFormat, чтобы ошибка громко падала на сборке.
- Арабская или ивритская раскладка остаётся слева направо: поставьте `dir="rtl"` и `lang` на документ, замените `left`/`right` в CSS на логические свойства и зеркальте иконки, несущие направление.
- Кнопка ломается на немецком: разрешите перенос, уберите фиксированную ширину и сократите исходную строку; расширение на 30–40 % — норма, а не баг перевода.
- Ноль отображается как «0 items», а русский ждёт «0 товаров»: убедитесь, что категория берётся из `Intl.PluralRules`, а не из `count === 1`.

## Первоисточники
- [Unicode CLDR: plural rules](https://cldr.unicode.org/index/cldr-spec/plural-rules) · [CLDR plural rules chart by language](https://www.unicode.org/cldr/charts/latest/supplemental/language_plural_rules.html)
- [ICU: MessageFormat guide](https://unicode-org.github.io/icu/userguide/format_parse/messages/) · [MDN: Intl.PluralRules](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Global_Objects/Intl/PluralRules)
- [W3C Internationalization: questions and answers](https://www.w3.org/International/questions/qa-i18n) · [W3C: structural markup and right-to-left text](https://www.w3.org/International/questions/qa-html-dir)
- [MDN: Intl.NumberFormat](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Global_Objects/Intl/NumberFormat) · [MDN: Intl.DateTimeFormat](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Global_Objects/Intl/DateTimeFormat)
