---
name: llm-guardrails
description: "Add safety guardrails to LLM apps: prompt injection defense, content filtering, PII protection, policy enforcement, and red-teaming. Use for safe production AI."
category: ai
tags: [llm-guardrails, ai, russian]
models: [sonnet, opus]
version: "1.1.0"
language: ru
original: llm-guardrails
author: ssrjkk
---
# Защитные ограничения LLM

Защищайте пользователей и состояние приложения проверками вне модели. Разделители, классификатор и корректный формат ответа не дают полномочий и не гарантируют безопасность.

## Быстрый старт

Начните с одной возможности только для чтения и узкой серверной политики. В примере доверенный код передаёт набор доступных пользователю документов; недоверенным остаётся только предложение модели. Инструмент или доступ к базе модель не получает.

## Когда использовать

- Устанавливайте внешнюю границу авторизации, если модель может предложить доступ к ресурсу или любое действие.
- Считайте ответы инструментов, результаты поиска и вложения недоверенными, даже если приложение получило их само.
- Для чувствительных данных учитывайте предметную область и язык при обнаружении, хранении и управлении доступом. Одной маскировки недостаточно.

## Порядок работы

1. Опишите данные и действия на границах доверия. Уберите ненужные инструменты и права.
2. Проверяйте структуру предложений модели. Личность, полномочия и доступ к ресурсу определяйте независимо от модели для каждого запроса.
3. Для побочных эффектов используйте отдельный процесс полномочий и подтверждения в месте исполнения; уверенность модели не имеет значения.
4. При неизвестном инструменте, неверных аргументах и недоступной проверке запрещайте действие. В журнале храните минимум данных о решении, без исходного текста и персональных данных.
5. На размеченной репрезентативной выборке проверяйте ложные отказы и пропуски. Следите за результатами решений.

## Примеры

Сохраните первый блок как `guard.py`, второй как `check_guard.py`. Валидатор возвращает только типизированное разрешение. Реальное чтение требует самостоятельной проверки в слое данных и ограниченного механизма доступа.

```python
# guard.py
from dataclasses import dataclass


@dataclass(frozen=True)
class ReadRequest:
    document_id: str


def authorize(proposal: object, allowed_ids: frozenset[str]) -> ReadRequest | None:
    if not isinstance(proposal, dict) or set(proposal) != {"action", "document_id"}:
        return None
    if proposal["action"] != "read_document":
        return None
    doc_id = proposal["document_id"]
    if not isinstance(doc_id, str) or doc_id not in allowed_ids:
        return None
    return ReadRequest(doc_id)
```

```python
# check_guard.py
from guard import ReadRequest, authorize

assigned = frozenset({"handbook"})
assert authorize({"action": "read_document", "document_id": "handbook"}, assigned) == ReadRequest("handbook")
assert authorize({"action": "read_document", "document_id": "calendar"}, assigned) is None
assert authorize({"action": "read_document", "document_id": 42}, assigned) is None
assert authorize({"action": "open_index", "document_id": "handbook"}, assigned) is None
```

## Проверка

- Запустите `python check_guard.py`: разрешённый доступ проходит; неправильный тип, недоступный документ и неподдерживаемое действие отклоняются.
- Проверки детерминированы и используют обычные записи. Они не проверяют модель, классификатор, защиту от внедрения инструкций, обнаружение персональных данных или доступ к хранилищу.
- Тестируйте схему, авторизацию и модерацию независимо. Успех в одной области ничего не доказывает в остальных.

## Диагностика

- Корректное предложение не проходит: проверьте контекст авторизации и назначенные ресурсы, прежде чем менять промпт.
- В журналах появились чувствительные поля: уберите исходный контекст и проверьте сохранённые данные и права доступа.
- Модель предлагает неизвестное действие: отклоните его и предложите разрешённый сценарий. Не расширяйте полномочия автоматически.

## Источники

- [OWASP: чрезмерные полномочия](https://genai.owasp.org/llm2026/llm032026-excessive-agency/)
- [NIST: профиль рисков генеративного ИИ](https://www.nist.gov/publications/artificial-intelligence-risk-management-framework-generative-artificial-intelligence)
