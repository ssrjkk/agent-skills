---
name: hl7-fhir
description: "Создание интеграций в здравоохранении с HL7 FHIR: ресурсы, операции, SMART on FHIR приложения и обмен клиническими данными. Для интероперабельности медицинских ИТ."
category: healthcare
tags: [hl7, fhir, healthcare, interoperability, smart-on-fhir, clinical, api, resources]
models: [sonnet, opus, gpt-6, gemini-3, glm-5]
version: "1.1.0"
created: 2026-09-29
updated: 2026-12-13
author: ssrjkk
---
# HL7 FHIR R4: поиск и интеграция

Материал посвящён чтению синтетического ответа поиска FHIR R4 и планированию интеграции с фиксированной версией. Пример локальный, не обращается к сети и не содержит данных пациентов или токенов.

## Быстрый старт

Зафиксируйте версию FHIR и руководство по реализации целевой системы. Поддерживаемые ресурсы, параметры и профили проверяйте по CapabilityStatement и руководству, а не предполагайте взаимозаменяемость R4 и R5.

## Когда использовать

- Для интеграции приложений и медицинских систем через версионированные ресурсы и профили.
- Для тестирования разбора по искусственным страницам ответа до включения реального клиента.
- Соответствие ресурса формату не устанавливает медицинскую достоверность, личность или полномочия.

## Порядок работы

1. Согласуйте версии, профили, терминологию, параметры поиска и взаимодействия. Проверяйте терминологию и ссылки отдельно от синтаксиса JSON.
2. Для пользовательского SMART App Launch получайте настройки из well-known endpoint FHIR-сервера. Используйте зарегистрированные redirect URI, проверку state и PKCE по руководству. Не угадывайте пути авторизации.
3. Различайте поисковые совпадения, включённые ресурсы и сообщения результата по search.mode. `Bundle.total` не равен числу объектов страницы. Ссылку продолжения воспринимайте как непрозрачную, но проверяйте полномочия и доверенность адреса до передачи учётных данных.
4. Ограничивайте ожидание и число страниц. Ошибки полномочий HTTP обрабатывайте отдельно от неожиданных OperationOutcome. Не журналируйте токены или медицинские данные.
5. Перед заявлением о совместимости проведите проверку официальным валидатором с согласованными профилями, терминологией и синтетическими случаями.

## Примеры

Сохраните как `fhir_pages.py` и `check_pages.py`. Функция читает страницы из локального словаря и извлекает ID Observation, совпавших с поиском. Учебный формат требует явных `entry.search.mode` и идентификаторов; это не универсальный валидатор. Неактивные ключи `urn:fixture:*` заменяют непрозрачные ссылки сервера.

```python
# fhir_pages.py
def observation_matches(pages, start, max_pages=10):
    if max_pages < 1:
        raise ValueError("page limit must be positive")
    url, visited, matches = start, set(), []
    while url is not None:
        if url in visited or len(visited) >= max_pages:
            raise ValueError("pagination cycle or limit")
        if url not in pages:
            raise ValueError("missing offline page")
        visited.add(url)
        bundle = pages[url]
        if bundle.get("resourceType") != "Bundle" or bundle.get("type") != "searchset":
            raise ValueError("expected searchset Bundle")
        for entry in bundle.get("entry", []):
            mode = entry.get("search", {}).get("mode")
            if mode not in {"match", "include", "outcome"}:
                raise ValueError("missing or unsupported search mode")
            resource = entry["resource"]
            if mode == "match" and resource["resourceType"] == "Observation":
                matches.append(resource["id"])
        next_links = [link["url"] for link in bundle.get("link", []) if link["relation"] == "next"]
        if len(next_links) > 1:
            raise ValueError("multiple continuation links")
        url = next_links[0] if next_links else None
    return matches
```

```python
# check_pages.py
from fhir_pages import observation_matches


def item(kind, mode, identity):
    resource = {"resourceType": kind, "id": identity}
    if kind == "Observation":
        resource.update(status="final", code={"text": "Synthetic fixture"})
    elif kind == "OperationOutcome":
        resource["issue"] = [{"severity": "information", "code": "informational"}]
    return {"resource": resource, "search": {"mode": mode}}


def page(entries, links=()):
    return {"resourceType": "Bundle", "type": "searchset", "entry": entries, "link": links}


a, b = "urn:fixture:a", "urn:fixture:b"
pages = {
    a: page([item("Observation", "match", "a"), item("Observation", "include", "related")],
            [{"relation": "next", "url": b}]),
    b: page([item("OperationOutcome", "outcome", "notice"), item("Observation", "match", "b")]),
}
assert observation_matches(pages, a) == ["a", "b"]

pages[b]["link"] = [{"relation": "next", "url": a}]
try:
    observation_matches(pages, a)
except ValueError as exc:
    assert str(exc) == "pagination cycle or limit"
else:
    raise AssertionError("cycle was not rejected")
```

## Проверка

- Запустите `python check_pages.py`: две страницы дают только поисковые совпадения без включённых ресурсов и диагностических сообщений. Цикл в ссылках вызывает ошибку.
- Отдельно тестируйте повреждённые ответы и обработку статусов на целевом интерфейсе; отдельно — профили, терминологию, SMART и доступность. Пример не подключается к ЭМК и этого не проверяет.

## Диагностика

- Пропали строки: проверьте `next`, полномочия, поддерживаемые параметры и сообщения OperationOutcome.
- Не сходится формат ресурса: проверьте версию, профиль и media type. Не переносите ресурс между версиями без преобразования.
- Авторизация успешна, но данных нет: проверьте scopes, контекст запуска и правила доступа сервера. Токен сам по себе не гарантирует доступ.

## Источники

- [HL7 FHIR R4: поиск](https://hl7.org/fhir/R4/search.html)
- [HL7 FHIR R4: CapabilityStatement](https://hl7.org/fhir/R4/capabilitystatement.html)
- [HL7 SMART App Launch 2.2: запуск и авторизация](https://hl7.org/fhir/smart-app-launch/app-launch.html)
- [HL7 FHIR R4: валидация](https://hl7.org/fhir/R4/validation.html)
