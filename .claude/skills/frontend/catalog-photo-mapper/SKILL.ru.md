---
name: catalog-photo-mapper
description: "Checks local catalog image mappings for missing files, decode errors, invalid SKUs and exact cross-brand or cross-category reuse; guides a reviewed, deterministic synchronization."
category: frontend
tags: [ecommerce, frontend, catalog, images, sqlite, testing, automation]
models: [sonnet, opus, gpt-6, gemini-3, glm-5]
version: 1.0.0
created: 2026-10-28
updated: 2026-10-28
language: ru
original: catalog-photo-mapper
author: ssrjkk
---
# Catalog Photo Mapper

## Когда использовать

Используйте для каталога с товарными записями и локальными фото. Сначала проверьте данные и файлы, затем вручную сверьте фото с артикулом, вариантом цвета, ракурсом и лицензией. По хешу нельзя узнать, что изображено.

## Быстрый старт

Нужен Python 3.11+ и Pillow. Сохраните пример как `audit.py`. Во временной папке создайте тестовое изображение и файл соответствий. Оформление и размеры задаёт дизайн каталога: стандартного требования 800 × 800 нет.

```bash
python -m pip install Pillow
mkdir images
python -c 'from PIL import Image; Image.new("RGB", (16, 16), "blue").save("images/watch.png")'
printf '%s\n' '[{"sku":"A1","brand":"A","category":"watch","image":"watch.png"}]' > catalog.json
```

## Примеры

<!-- catalog-quality-smoke -->
```python
import hashlib
import json
import sys
from collections import defaultdict
from pathlib import Path

from PIL import Image


def audit(root: Path, products: list[dict[str, str]]) -> list[str]:
    errors = []
    owners = defaultdict(set)
    skus = set()
    for row in products:
        sku, brand, category, image = (row[key].strip() for key in ("sku", "brand", "category", "image"))
        if not all((sku, brand, category, image)) or sku in skus:
            errors.append(f"invalid or duplicate SKU: {sku!r}")
            continue
        skus.add(sku)
        path = (root / image).resolve()
        if not path.is_relative_to(root) or not path.is_file():
            errors.append(f"{sku}: image missing or outside catalog: {image}")
            continue
        try:
            with Image.open(path) as photo:
                photo.load()
                if photo.width != photo.height:
                    errors.append(f"{sku}: not square: {photo.width}x{photo.height}")
            with path.open("rb") as raw:
                digest = hashlib.file_digest(raw, "sha256").hexdigest()
        except (OSError, Image.DecompressionBombError):
            errors.append(f"{sku}: unreadable image: {image}")
            continue
        owners[digest].add((brand.casefold(), category.casefold()))
    for digest, groups in sorted(owners.items()):
        if len(groups) > 1:
            errors.append(f"shared image bytes {digest[:12]}: {sorted(groups)}")
    return errors


if __name__ == "__main__":
    root = Path(sys.argv[1]).resolve()
    try:
        rows = json.loads(Path(sys.argv[2]).read_text(encoding="utf-8"))
        if not isinstance(rows, list):
            raise ValueError("expected a JSON array")
        issues = audit(root, rows)
    except (AttributeError, KeyError, OSError, TypeError, ValueError) as error:
        raise SystemExit(f"invalid input: {error}") from error
    print("\n".join(issues) if issues else "OK")
    raise SystemExit(bool(issues))
```

```bash
python audit.py images catalog.json
```

## Пошаговая проверка

1. Выберите единственный источник данных: CMS, БД или манифест. Остальные копии должны генерироваться из него.
2. Определите роли фото, которым нужна уникальность. Явно задокументируйте общие иконки и заглушки и исключите их из проверки основных фото.
3. Сверьте предложенные изменения по артикулам до публикации. Если нужна запись в SQLite, отдельно согласуйте транзакцию, сделайте резервную копию, проверьте затронутые строки и отрепетируйте откат. Не перезаписывайте правки CMS при старте сервера.

## Валидация

Хороший пример печатает `OK`. Укажите те же байты под другим именем для другого бренда или категории: получите коллизию и код 1. Укажите отсутствующий файл: получите ошибку. Галерею и лицензии на фото проверьте отдельно до публикации.

## Ограничения и диагностика

SHA-256 видит одинаковые байты, но не изменения размера и перекодирование. Если это нужно, добавьте отдельно проверенное сравнение по визуальному сходству. Пример проверяет декодирование и квадратное соотношение, а не качество изображения, доступность, галерею, запись в БД или синхронизацию с CMS. Синонимы брендов нормализуйте заранее.

## Источники

- [Pillow Image API](https://pillow.readthedocs.io/en/stable/reference/Image.html)
- [Python file hashing](https://docs.python.org/3/library/hashlib.html)
- [SQLite transactions](https://www.sqlite.org/lang_transaction.html)
