---
name: api-security
description: "Защищайте API явными проверками доступа, ограничениями данных и ресурсов и наблюдаемыми решениями политики."
category: security
tags: [api-security, security, russian]
models: [sonnet, opus]
version: 1.1.0
language: ru
original: api-security
author: ssrjkk
---
# Безопасность API

## Когда использовать

- Проверка границ доступа, контрактов публичных методов или обновлений API.
- Демонстрация получает доверенные данные пользователя и проверяет прикладную политику. HTTP и аутентификация не реализованы.

## Зависимости

```bash
python --version
```

## Быстрый старт

Сохраните как `demo.py` и запустите команду ниже.

```python
from dataclasses import dataclass

@dataclass(frozen=True)
class Principal:
    tenant_id: str
    scopes: frozenset[str]

def find_report(principal: Principal, report_id: str) -> tuple[int, str]:
    records = {("north", "weekly"): "North weekly report"}
    if "reports:read" not in principal.scopes:
        return 403, "Permission required"
    title = records.get((principal.tenant_id, report_id))
    if title is None:
        return 404, "Report not found"
    return 200, title

reader = Principal("north", frozenset({"reports:read"}))
viewer = Principal("north", frozenset())
assert find_report(reader, "weekly") == (200, "North weekly report")
assert find_report(reader, "unpublished") == (404, "Report not found")
assert find_report(viewer, "weekly") == (403, "Permission required")
print("API authorization policy OK")
```

```bash
python demo.py
```

## Примеры

```text
Граница HTTP: аутентификация → разбор и ограничения → авторизация → запрос в доверенной области.
Ожидание: разрешённое чтение 200, нет права 403, отчёта нет 404.
```

## Пошагово

1. Получайте пользователя, организацию и scopes из доверенной серверной аутентификации, а не из данных запроса.
2. Проверяйте доступ к операции и объекту на всех путях, включая пакетные запросы и записи. Ограничивайте выборку на уровне хранилища.
3. Задайте схему, предельные размеры, пагинацию и стоимость запросов. Настройте квоты и таймауты дорогих операций.
4. Задайте HTTP-ошибки и логируйте решения без учётных данных и чувствительного содержимого. Не смешивайте сбой аутентификации (обычно 401) и решение по правам уже известного пользователя.
5. Проверяйте контроллеры вместе с хранилищем и тем же слоем аутентификации, что используется в продакшене.

## Проверка

- Локальный пример покрывает обычное чтение, отсутствие ресурса и отказ роли без права чтения.
- Перед выпуском отдельно проверьте HTTP-слой, изоляцию организаций в реальном хранилище, ответы, лимиты и журналы.

## Устранение неполадок

- Ответы расходятся: централизуйте обработку политики и оставляйте причину только в безопасном журнале.
- Ложные срабатывания квот: сначала проверьте стоимость операции и выбранные границы пользователя и организации.

## Первоисточники

- [OWASP API Security Top 10 (2023)](https://owasp.org/API-Security/editions/2023/en/0x11-t10/)
- [OWASP Authorization Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Authorization_Cheat_Sheet.html)
- [HTTP semantics](https://www.rfc-editor.org/rfc/rfc9110.html)
