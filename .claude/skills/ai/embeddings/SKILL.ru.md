---
name: embeddings
description: "Work with text embeddings: model selection, vectorization, similarity, clustering, and caching for search and retrieval. Use for semantic representation of text."
category: ai
tags: [embeddings, ai, russian]
models: [sonnet, opus]
version: "1.0"
language: ru
original: embeddings
author: ssrjkk
---
# Эмбеддинги

> Выбирайте и проверяйте векторные представления до внедрения в поиск.

## Быстрый старт

Сохраните полный блок Python ниже как `demo.py` и запустите. Пример использует только синтетические данные.

```bash
python3 -I -S demo.py
```

## Когда использовать

- Векторы полезны, когда смысл совпадает, а формулировки различаются.
- Сохраняйте лексический baseline для точных имён, ошибок и идентификаторов.

## Практики

- Для косинуса нормализуйте оба вектора или разделите на обе нормы; скалярное произведение не равно косинусу.
- Включайте в пространство ключей кэша и индекса идентификатор и версию модели, версию препроцессинга, размерность и нормализацию.
- Векторы запроса и документа должны быть совместимы; у моделей могут быть разные префиксы query/document. Не пишите приватный текст в логи ключей.

## Зависимости

Python 3.11+ и стандартная библиотека; пакеты, ключи и сеть не нужны.

## Примеры

```python
from math import fsum, hypot, isclose, isfinite

Vector = tuple[float, ...]

def unit(vector: Vector) -> Vector:
    if not vector or not all(isfinite(x) for x in vector):
        raise ValueError("expected a finite non-empty vector")
    scale = max(map(abs, vector))
    if scale == 0:
        raise ValueError("zero vector")
    scaled = tuple(x / scale for x in vector)
    norm = hypot(*scaled)
    return tuple(x / norm for x in scaled)

def cosine(a: Vector, b: Vector) -> float:
    if len(a) != len(b):
        raise ValueError("dimension mismatch")
    score = fsum(x * y for x, y in zip(unit(a), unit(b), strict=True))
    return max(-1.0, min(1.0, score))

docs: dict[str, Vector] = {"billing": (0.0, 4.0), "deploy": (2.0, 0.0)}
assert isclose(cosine((20.0, 0.0), docs["deploy"]), 1.0)
assert isclose(cosine((1e308, 1e308), (1.0, 1.0)), 1.0)
assert sorted(docs, key=lambda key: (-cosine((1.0, 0.0), docs[key]), key))[0] == "deploy"
for bad in [(0.0, 0.0), (1.0,), (float("nan"), 1.0)]:
    try:
        cosine((1.0, 0.0), bad)
    except ValueError:
        pass
    else:
        raise AssertionError(f"accepted {bad}")
print("cosine: PASS")
```

## Пошагово

1. Создайте отложенные запросы с релевантными ID и лексический baseline.
2. Зафиксируйте происхождение энкодера и индекса; при несовместимости соберите новую коллекцию.
3. Сравните точный косинус и приближённый индекс на одном доступном корпусе и k.
4. Выбирайте размерность и параметры по совместным замерам recall, p95 и стоимости.

## Проверка

- Пример проверяет стабильный top-1, инвариантность к масштабу и отказ на неверных векторах. Векторы заданы вручную, а не получены моделью.
- Если релевантных документов несколько, делите число найденных релевантных ID на их полное размеченное число для каждого запроса, затем усредняйте. Опишите обработку запросов без разметки.

## Диагностика

- При изменении выдачи после обновления сначала сравните версии индекса и препроцессинг, а не пороги похожести.

## Источники

- [OpenAI: Vector embeddings](https://developers.openai.com/api/docs/guides/embeddings)
