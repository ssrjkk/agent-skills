---
name: i18n-audit
description: "Audit localization message catalogs for key parity across locales, placeholder and plural-category mismatches, plural shape errors and extra keys before translations ship."
category: frontend
tags: [i18n, l10n, localization, translations, pluralization, catalog, audit, frontend]
models: [sonnet, opus, gpt-6, gemini-3, glm-5]
version: 1.0.0
created: 2026-12-21
updated: 2026-12-21
author: ssrjkk
---

# Localization Catalog Audit

> A missing translation shows English, a mismatched placeholder shows `{count}` to a customer, and a missing plural form shows "5 товар". The linter catches all three before release.

## Quick Start
1. Export each locale's message catalog as JSON (`en.json`, `ru.json`, …); the first file is the base locale everything else is compared with.
2. Run `python i18n_lint.py en.json ru.json` and fix every finding: missing and extra keys, placeholder mismatches, plural shape errors and plural categories.
3. Rerun until the output is `Catalogs OK`, then check the rendered UI for expansion, right-to-left layout and locale-aware numbers and dates.

## When to Use
- Before shipping a new language, a new screen or a renamed key in a product with more than one locale catalog.
- When plural strings were copied from English and break in Russian, Polish or Arabic.
- When a release changed `{count}` to `{total}` in one locale only, or a key was removed from the base catalog and left behind elsewhere.
- For copy tone and voice see `communications/humanize-copy-pro`; for typography of mixed scripts see `design/typography-scale`.

## Best Practices
- **Same keys in every locale.** The base catalog is the contract: every key exists in every locale, and every locale key exists in the base. Run the linter in CI; a missing key must fail the build, not fall back silently.
- **Placeholders are part of the contract.** `{count}` in English must be `{count}` in every translation — same names, same set. Never rename a placeholder during translation, and never build sentences by concatenating translated fragments; use full messages with named placeholders.
- **Plurals follow CLDR, not English.** English needs `one` and `other`; Russian needs `one`, `few`, `many`, `other`; Arabic needs `zero`, `one`, `two`, `few`, `many`, `other`. At runtime select the category with `Intl.PluralRules` (or ICU MessageFormat) instead of `count === 1 ? a : b`.
- **Keep plural objects and plain strings apart.** A key is either a plural object in every locale or a plain string in every locale; mixing shapes breaks the runtime formatter.
- **Format numbers, dates and currency by locale.** Use `Intl.NumberFormat`, `Intl.DateTimeFormat` and `Intl.RelativeTimeFormat` with the active locale; never hard-code `1,234.50` or `MM/DD/YYYY` in a message.
- **Design for expansion and direction.** Translated text is commonly 30–40 % longer than English (German, Russian, Finnish); avoid fixed-width buttons and single-line labels. Use CSS logical properties (`margin-inline-start`, `padding-inline-end`, `text-align: start`) so right-to-left locales mirror without a second stylesheet, and set `dir="rtl"` plus `lang` on the page.
- **Keep text out of images and code.** User-facing strings live in catalogs, not in components or screenshots; give translators context (screenshot, character limit, tone note) per key.
- **Pseudo-localize before real translations.** A pseudo-locale such as `[!! Šéŕṽíçé ñööţ !!]` exposes truncation, missing keys and hard-coded strings in one pass; then test a real right-to-left locale.
- **Test with real plural numbers.** Check 0, 1, 2, 5, 11, 21 and 101 in each locale; these cover the category boundaries that English never reveals.

## Dependencies
Python 3.10+ and no packages for the linter. A browser for checking the rendered UI with real locales.

## Examples

The base catalog, `en.json` (nested namespaces are flattened; a dict made only of plural categories stays a plural object):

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

A Russian catalog with five typical defects (`ru.json`):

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

The linter: exit code 1 lists every finding; a clean pair prints `Catalogs OK`.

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

What the linter prints for the two files above, and the corrected Russian catalog (`ru.json`) that passes:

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

## Step-by-Step
1. Export every locale catalog as JSON with the same structure; keep one source of truth (the repository, not a spreadsheet copy).
2. Run the linter with the base locale first: `python i18n_lint.py en.json ru.json ar.json`.
3. Fix missing keys by translating the base message with its context; fix extra keys by deleting stale entries or restoring them in the base catalog.
4. Fix placeholder mismatches by copying the placeholder names from the base message; fix plural shapes by converting plain strings to full plural objects and vice versa.
5. Add every CLDR plural category the locale needs, and check the runtime formatter uses `Intl.PluralRules` or ICU rather than an `if` on `count`.
6. Grep the UI for hard-coded strings, then pseudo-localize and check expansion, truncation and right-to-left layout with real numbers (0, 1, 2, 5, 21, 101).
7. Put the linter in CI so a catalog change without the matching locale update fails the build.

## Validation
- `python i18n_lint.py en.json ru.json` exits 1 on the defective pair with exactly five findings: missing key `search.placeholder`, extra key `cart.promo`, placeholder mismatch on `cart.checkout`, plural shape mismatch on `files.selected` and missing `many` for `cart.items`.
- With the corrected `ru.json` the same command exits 0 and prints `Catalogs OK`.
- The runtime uses `Intl.PluralRules` (or ICU) for plural selection and `Intl.NumberFormat`/`Intl.DateTimeFormat` for numbers and dates; numbers 0, 1, 2, 5, 21 and 101 render correct forms in every locale.
- A pseudo-locale pass shows no truncation in buttons or single-line labels and no untranslated hard-coded strings.
- The linter checks catalog structure only; it cannot judge translation quality, tone or context — native review remains a separate step.

## Troubleshooting
- A nested namespace such as `{"menu": {"other": "Other"}}` is read as a plural object: keep a plain string key inside the namespace or rename it; plural objects must contain only plural categories and strings.
- A locale not listed in `REQUIRED` is skipped for plural categories: add its CLDR categories (for example `pl`: `one`, `few`, `many`, `other`; `ja`: `other`) to the dictionary.
- The runtime shows `{count}` literally: the placeholder was renamed in translation; restore the base name or use ICU MessageFormat so the failure is loud at build time.
- Arabic or Hebrew layout stays left-to-right: set `dir="rtl"` and `lang` on the document, replace `left`/`right` CSS with logical properties and mirror icons that carry direction.
- A button breaks in German: allow wrapping, drop the fixed width and shorten the source string; expansion of 30–40 % is normal, not a translation bug.
- Zero renders as "0 items" but Russian expects "0 товаров": make sure the plural category comes from `Intl.PluralRules`, not from `count === 1`.

## Primary Sources
- [Unicode CLDR: plural rules](https://cldr.unicode.org/index/cldr-spec/plural-rules) · [CLDR plural rules chart by language](https://www.unicode.org/cldr/charts/latest/supplemental/language_plural_rules.html)
- [ICU: MessageFormat guide](https://unicode-org.github.io/icu/userguide/format_parse/messages/) · [MDN: Intl.PluralRules](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Global_Objects/Intl/PluralRules)
- [W3C Internationalization: questions and answers](https://www.w3.org/International/questions/qa-i18n) · [W3C: structural markup and right-to-left text](https://www.w3.org/International/questions/qa-html-dir)
- [MDN: Intl.NumberFormat](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Global_Objects/Intl/NumberFormat) · [MDN: Intl.DateTimeFormat](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Global_Objects/Intl/DateTimeFormat)
