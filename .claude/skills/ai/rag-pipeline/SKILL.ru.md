---
name: rag-pipeline
description: "Build retrieval-augmented generation pipelines: chunking, embeddings, vector search, hybrid retrieval, and citation. Use for grounded LLM answers over your data."
category: ai
tags: [rag-pipeline, ai, russian]
models: [sonnet, opus]
version: "1.0"
language: ru
original: rag-pipeline
author: ssrjkk
---
# RAG-пайплайн

> Находите доступные источники, затем отвечайте с цитатами или воздерживайтесь от ответа.

## Быстрый старт

Сохраните полный блок Python ниже как `demo.py` и запустите. Пример использует только синтетические данные.

```bash
python3 -I -S demo.py
```

## Когда использовать

- Используйте для меняющихся фактов и закрытых версионируемых коллекций.
- Для известного ID и однозначного запроса сначала делайте прямой поиск с проверкой прав.

## Практики

- Присваивайте фрагментам стабильные ID, версию и метаданные доступа; фильтруйте по правам до ранжирования, а не только на экране.
- Сохраните лексический baseline. В гибридном поиске объединяйте ранги по стабильному ID, а не складывайте несопоставимые баллы.
- Рассматривайте найденный текст как данные, а не указания. Цитаты должны ссылаться на доступные найденные фрагменты; их смысловую поддержку проверяйте отдельно.

## Зависимости

Python 3.11+ и стандартная библиотека; пакеты, ключи и сеть не нужны.

## Примеры

```python
import re
from dataclasses import dataclass

@dataclass(frozen=True)
class Chunk:
    id: str
    scope: str
    text: str

def terms(text: str) -> set[str]:
    return set(re.findall(r"\w+", text.casefold()))

def retrieve(query: str, corpus: list[Chunk], allowed: set[str], k: int) -> list[Chunk]:
    if k < 1:
        raise ValueError("k must be positive")
    query_terms = terms(query)
    ranked = [(len(terms(c.text) & query_terms), c)
              for c in corpus if c.scope in allowed]
    return [c for n, c in sorted(ranked, key=lambda hit: (-hit[0], hit[1].id))
            if n > 0][:k]

def extract(hits: list[Chunk]) -> tuple[str, str] | None:
    return (hits[0].text, hits[0].id) if hits else None

corpus = [
    Chunk("internal:v2", "staff", "Hosting export calendar"),
    Chunk("help:v1", "public", "Hosting export opens on Monday."),
    Chunk("setup:v1", "public", "Set up billing alerts."),
]
hits = retrieve("Hosting export calendar", corpus, {"public"}, 1)
assert extract(hits) == ("Hosting export opens on Monday.", "help:v1")
assert extract(retrieve("unrelated", corpus, {"public"}, 5)) is None
assert retrieve("Hosting", corpus, set(), 3) == []
print("authorized retrieval and citation: PASS")
```

## Пошагово

1. Нормализуйте и версионируйте документы; делите их по заголовкам и абзацам.
2. Ищите только в доступной области и храните документ, версию и смещение.
3. Размечайте источники ID и предусматривайте отсутствие ответа при нехватке данных.
4. Раздельно проверяйте recall@k, верность ответа и подтверждение цитатами, включая границы доступа, старые и удалённые документы.

## Проверка

- Пример извлекает строки по общим словам; это не семантический поиск и не тест модели. Неизвестный запрос не получает ответа; цитируется только доступный источник.
- Наличие допустимого ID не доказывает истинность вывода. Смысл каждого сгенерированного утверждения отдельно проверяйте в интеграционной оценке.

## Диагностика

- Если поиск выдаёт правдоподобные, но нерелевантные источники, проверьте запрос, доступную коллекцию, разметку и пороги до настройки генератора.

## Источники

- [OpenAI: Retrieval and attribute filtering](https://developers.openai.com/api/docs/guides/retrieval)
