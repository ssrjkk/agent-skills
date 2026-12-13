---
name: catalog-photo-mapper
description: "Checks local catalog image mappings for missing files, decode errors, invalid SKUs and exact cross-brand or cross-category reuse; guides a reviewed, deterministic synchronization."
category: frontend
tags: [ecommerce, frontend, catalog, images, sqlite, testing, automation]
models: [sonnet, opus, gpt-6, gemini-3, glm-5]
version: 1.0.0
created: 2026-10-28
updated: 2026-10-28
author: ssrjkk
---
# Catalog Photo Mapper

## When to Use

Use this for a catalog that already has product rows and local image assets. First audit metadata and file bytes; then have a reviewer match the photo to the specific SKU, color, orientation and license. A hash cannot recognize a product.

## Quick Start

Use Python 3.11+ and Pillow. Save the example as `audit.py`. In a disposable folder, create a test image and a separate mapping file. Theme and image dimensions should come from the product design; 800 × 800 is not a general requirement.

```bash
python -m pip install Pillow
mkdir images
python -c 'from PIL import Image; Image.new("RGB", (16, 16), "blue").save("images/watch.png")'
printf '%s\n' '[{"sku":"A1","brand":"A","category":"watch","image":"watch.png"}]' > catalog.json
```

## Examples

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

## Step-by-Step

1. Pick the CMS, database or manifest as the only authoring source and list other copies as generated outputs.
2. Decide which asset roles must be unique. Document explicit exceptions for shared icons or placeholders; omit those roles from the primary-photo audit.
3. Review proposed mapping changes by SKU before publishing. For SQLite, use a separately approved transaction with a backup, affected-row checks and a rollback rehearsal. Never silently override CMS edits on process startup.

## Validation

The clean fixture prints `OK`. Give a second brand/category the same bytes under another filename and expect a collision with exit code 1; point at a missing file and expect it to be flagged. Verify gallery behavior and licensed imagery separately before publishing.

## Limits and Troubleshooting

SHA-256 catches exact byte reuse, not resizes or re-encodes. Extend with reviewed perceptual similarity only if needed. The demo uses a square policy and enforces readable images; not visual fidelity, accessibility, gallery behavior, database writes or CMS sync. Normalize production aliases upstream rather than assuming similarly spelled brands are identical.

## References

- [Pillow Image API](https://pillow.readthedocs.io/en/stable/reference/Image.html)
- [Python file hashing](https://docs.python.org/3/library/hashlib.html)
- [SQLite transactions](https://www.sqlite.org/lang_transaction.html)
