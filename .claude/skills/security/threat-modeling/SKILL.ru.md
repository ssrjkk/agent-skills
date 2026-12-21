---
name: threat-modeling
description: "Стройте и проверяйте STRIDE-модель угроз: активы, границы доверия, угрозы с конкретными мерами защиты или принятыми рисками с датой пересмотра — с валидатором перед утверждением."
category: security
tags: [security, threat-modeling, stride, architecture, risk, review, audit]
models: [sonnet, opus, gpt-6, gemini-3, glm-5]
version: 1.0.0
created: 2026-12-21
updated: 2026-12-21
language: ru
original: threat-modeling
author: ssrjkk
---

# Моделирование угроз

> Модель угроз — это короткий структурированный разговор о том, что может пойти не так на каждой границе, и о том, что вы решили с этим делать.

## Быстрый старт
1. Перечислите активы, которые стоит защищать, и границы доверия, которые они пересекают (браузер → API, API → база, провайдер → вебхук-эндпоинт).
2. Заполните `threat-model.json` по шаблону: одна угроза на строку с границей, активом, категорией STRIDE, статусом, владельцем и конкретной мерой защиты либо принятием с датой пересмотра.
3. Запустите `python threat_model_lint.py threat-model.json`; закройте все находки до ревью, затем подтвердите меры защиты в коде или тестах, а не на слово в таблице.

## Когда использовать
- Когда проектируете новый сервис, интеграцию, платёжный путь, админ-поверхность или экспорт данных.
- Перед security-ревью, пентестом, релизным гейтом или изменением архитектуры.
- Когда случился неприятный инцидент и команда хочет найти похожие дыры на других границах.
- Для записи решения о контроле смотрите `engineering/adr`; для веб-чек-листа — `security/owasp-web-security`; для рисков LLM — `ai/llm-guardrails`.

## Лучшие практики
- **Начинайте с активов и границ, а не с атак.** Нарисуйте поток данных: какие данные и возможности есть, где они живут и где пересекают границу доверия (пользователь → сервер, сервис → сервис, третья сторона → вебхук, админ → продакшен). Угрозы живут на пересечениях.
- **Задавайте STRIDE на каждой границе.** Для каждого пересечения прогоните шесть вопросов — Spoofing, Tampering, Repudiation, Information disclosure, Denial of service, Elevation of privilege — и оставляйте только правдоподобные для этого актива угрозы.
- **Одна конкретная угроза на строку.** «Cookie сессии украдена с общего ноутбука и переиграна» проверяемо; «взлом» — нет. Ссылайтесь на актив и границу, чтобы читатель мог нарисовать картинку по таблице.
- **У каждой угрозы есть владелец и решение.** Mitigated: конкретная мера защиты (механизм, а не лозунг), существующая в коде, конфигурации или тесте. Accepted: обоснование и дата пересмотра `YYYY-MM-DD`, потому что риск, к которому не возвращаются, тихо забывается. Открытые угрозы блокируют утверждение.
- **Предпочитайте контроли, которые падают закрыто.** Default deny, минимальные привилегии, серверная валидация, подписанные и короткоживущие токены, append-only аудит, rate limits и изоляция арендаторов; называйте проверку, которая доказывает работу контроля.
- **Думайте как инсайдер и интегратор.** Добавьте abuse cases: что может сделать аутентифицированный пользователь с низкими правами, что может прислать скомпрометированная третья сторона, что может сломать оператор по ошибке продакшен-инструментами.
- **Пересматривайте модель при изменении системы.** Держите её в репозитории рядом с кодом (и рядом с ADR); обновляйте в том же pull request, который добавляет границу, хранилище или интеграцию.
- **Линтер проверяет форму, суть подтверждайте сами.** Валидатор ловит пропущенные поля, неизвестные границы или активы, неверные категории STRIDE, границы без угроз, непокрытые буквы STRIDE, открытые риски и принятые риски без даты пересмотра. Он не может доказать существование контроля — подтверждайте меры защиты тестами, конфигурацией или пентестом.
- **Держите модель достаточно маленькой, чтобы ей пользовались.** Десять–тридцать строк на сервис лучше таблицы на двести строк, которую никто не читает; объединяйте дубликаты и выводите строки, которые больше не соответствуют системе.

## Зависимости
Для валидатора нужен Python 3.10+ и никаких пакетов. Заполнить границы помогает эскиз потока данных (доска или `design/diagram-as-code`).

## Примеры

Шесть вопросов STRIDE, которые задают на каждой границе:

```text
STRIDE                   question for the boundary                            typical controls
Spoofing                 can someone pretend to be another user or service?   authentication, mTLS, signed requests, short-lived tokens
Tampering                can data or code change in transit or at rest?       integrity checks, signatures, validation, immutable logs
Repudiation              can an actor deny doing something?                   audit logs with identity, timestamps, append-only storage
Information disclosure   can data leak to the wrong reader?                   least privilege, encryption, redaction, clean error messages
Denial of service        can one actor exhaust a shared resource?             rate limits, quotas, timeouts, circuit breakers, queues
Elevation of privilege   can a low-privilege actor gain more rights?          least-privilege roles, tenant isolation, re-auth for admin actions
```

Черновик модели для портала счетов, `threat-model.json`, с восемью проблемами, которые должен поймать валидатор:

```json
{
  "system": "Invoice portal",
  "assets": ["invoice data", "session tokens", "payment webhook secret"],
  "boundaries": [
    {"name": "browser to API"},
    {"name": "API to database"},
    {"name": "payment provider to API"},
    {"name": "admin CLI to API"}
  ],
  "threats": [
    {"id": "T1", "boundary": "browser to API", "asset": "session tokens", "stride": "Spoofing", "threat": "Stolen session cookie replayed from another device", "status": "mitigated", "mitigation": "HttpOnly, Secure, SameSite cookies and re-authentication for payouts", "owner": "platform"},
    {"id": "T2", "boundary": "browser to API", "asset": "invoice data", "stride": "Tampering", "threat": "Client edits the amount before the request", "status": "mitigated", "mitigation": "Server-side totals and optimistic locking on invoice rows", "owner": "invoices"},
    {"id": "T4", "boundary": "payment provider to API", "asset": "payment webhook secret", "stride": "Spoofing", "threat": "Forged payment webhook triggers an invoice refund", "status": "mitigated", "mitigation": "", "owner": "payments"},
    {"id": "T5", "boundary": "browser to API", "asset": "invoice data", "stride": "Denial of service", "threat": "Large export requests exhaust the API workers", "status": "open", "owner": "platform"},
    {"id": "T6", "boundary": "API to cache", "asset": "invoice data", "stride": "Information disclosure", "threat": "Cache keys leak invoice data across tenants", "status": "mitigated", "mitigation": "Tenant id in every cache key and encrypted cache payloads", "owner": "platform"},
    {"id": "T7", "boundary": "API to database", "asset": "audit log", "stride": "Tampering", "threat": "Attacker edits audit rows to hide a refund", "status": "mitigated", "mitigation": "Append-only audit table with hash chain", "owner": "platform"},
    {"id": "T8", "boundary": "API to database", "asset": "invoice data", "stride": "Phishing", "threat": "Staff are tricked into exporting all invoices", "status": "mitigated", "mitigation": "Export requires manager approval and is logged", "owner": "invoices"},
    {"id": "T9", "boundary": "payment provider to API", "asset": "invoice data", "stride": "Repudiation", "threat": "Provider denies sending a capture event", "status": "accepted", "rationale": "Provider deliver receipts are signed and kept for 90 days", "owner": "payments"}
  ]
}
```

Валидатор, `threat_model_lint.py`: код выхода 1 перечисляет каждую находку; полная модель печатает `Threat model OK`.

```python
import json
import re
import sys
from pathlib import Path

STRIDE = ("Spoofing", "Tampering", "Repudiation", "Information disclosure", "Denial of service", "Elevation of privilege")
STATUSES = {"open", "mitigated", "accepted"}
DATE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
EMPTY_VALUES = {"", "tbd", "todo", "n/a", "none", "-"}


def filled(value: object) -> bool:
    return isinstance(value, str) and value.strip().lower() not in EMPTY_VALUES and len(value.strip()) >= 10


def lint(model: dict) -> list[str]:
    problems: list[str] = []
    assets = set(model.get("assets") or [])
    boundaries = [item.get("name", "") for item in model.get("boundaries") or []]
    if not assets:
        problems.append("model: add at least one asset")
    if not boundaries:
        problems.append("model: add at least one trust boundary")
    seen: set[str] = set()
    covered: set[str] = set()
    boundaries_hit: set[str] = set()
    for threat in model.get("threats") or []:
        ident = str(threat.get("id", "")).strip()
        if not ident:
            problems.append("threat: missing id")
            continue
        if ident in seen:
            problems.append(f"{ident}: duplicate id")
        seen.add(ident)
        boundary, asset, stride, status = threat.get("boundary"), threat.get("asset"), threat.get("stride"), threat.get("status")
        if boundary not in boundaries:
            problems.append(f'{ident}: unknown boundary "{boundary}"')
        else:
            boundaries_hit.add(boundary)
        if asset not in assets:
            problems.append(f'{ident}: unknown asset "{asset}"')
        if stride not in STRIDE:
            problems.append(f'{ident}: invalid stride "{stride}"')
        else:
            covered.add(stride)
        if status not in STATUSES:
            problems.append(f'{ident}: invalid status "{status}"')
        elif status == "open":
            problems.append(f"{ident}: open threat: mitigate it or accept it with a review date")
        elif status == "mitigated" and not filled(threat.get("mitigation")):
            problems.append(f"{ident}: mitigated threat needs a concrete mitigation")
        elif status == "accepted" and not (filled(threat.get("rationale")) and DATE.fullmatch(str(threat.get("review", "")))):
            problems.append(f"{ident}: accepted threat needs a rationale and a review date (YYYY-MM-DD)")
    for boundary in boundaries:
        if boundary not in boundaries_hit:
            problems.append(f'boundary-without-threats "{boundary}"')
    for stride in STRIDE:
        if stride not in covered:
            problems.append(f"missing-stride {stride}")
    return problems


if __name__ == "__main__":
    model = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    problems = lint(model)
    print("\n".join(problems) if problems else "Threat model OK")
    raise SystemExit(1 if problems else 0)
```

Что валидатор печатает для черновика и какие исправления делают модель проходящей:

```text
T4: mitigated threat needs a concrete mitigation
T5: open threat: mitigate it or accept it with a review date
T6: unknown boundary "API to cache"
T7: unknown asset "audit log"
T8: invalid stride "Phishing"
T9: accepted threat needs a rationale and a review date (YYYY-MM-DD)
boundary-without-threats "admin CLI to API"
missing-stride Elevation of privilege

Fix: give T4 a real control (HMAC webhook verification with timestamp tolerance);
accept T5 with a rationale and review date; move T6 under an existing boundary;
change T7 asset to "invoice data"; make T8 "Elevation of privilege"; add a review
date to T9; add one threat for "admin CLI to API". Second run: Threat model OK
```

## По шагам
1. Набросайте поток данных: внешние акторы, сервисы, хранилища, третьи стороны и каждую границу доверия между ними.
2. Перечислите активы и то, что каждая граница переносит или контролирует.
3. Для каждой границы задайте шесть вопросов STRIDE и запишите правдоподобные угрозы строками с id, границей, активом и категорией.
4. Для каждой угрозы выберите ответ: снизить с названным контролем, принять с обоснованием и датой пересмотра или оставить открытой как отслеживаемое действие с владельцем.
5. Запустите `threat_model_lint.py`; исправьте неизвестные ссылки, неверные категории, пустые меры защиты, границы без угроз и непокрытые буквы STRIDE.
6. Подтвердите каждую меру защиты там, где она живёт: тест, конфигурация, инфраструктурная политика или ручная проверка; ссылку запишите в текст меры.
7. Проведите ревью модели с командой, закоммитьте её рядом с кодом и обновляйте в pull request, который добавляет границу, хранилище или интеграцию.

## Валидация
- `python threat_model_lint.py threat-model.json` завершается с кодом 1 на черновике и восемью находками: пустая мера защиты у T4, открытая T5, неизвестная граница у T6, неизвестный актив у T7, неверная категория у T8, принятая T9 без даты пересмотра, граница `admin CLI to API` без угроз и пропущенная категория `Elevation of privilege`.
- После перечисленных исправлений та же команда завершается с кодом 0 и печатает `Threat model OK`; все шесть категорий STRIDE покрыты, у каждой границы есть хотя бы одна угроза, а у каждого принятого риска — обоснование и дата пересмотра.
- Дубликаты id угроз, пустые активы или границы, неверные статусы и заглушки вроде `TBD` в мерах защиты помечаются.
- Валидатор проверяет полноту модели, а не безопасность системы: каждой мере защиты всё ещё нужно подтверждение в коде, конфигурации, тестах или пентесте.

## Решение проблем
- Каждой границе нужны все буквы STRIDE: это не так; задавайте все шесть вопросов, но записывайте только правдоподобные угрозы. Покрытие проверяется по всей модели, а не по строке.
- У границы нет угроз: либо это не настоящая граница доверия (объедините её), либо команда ещё не задала вопросы; добавьте угрозу, которая беспокоила в последнем инциденте.
- Угроза принята, но дата пересмотра прошла: откройте её заново, перепроверьте обоснование и поставьте новую дату или закройте мерой защиты.
- Модель слишком длинная для ревью: группируйте по границам, убирайте дубликаты и выводите строки, которые больше не соответствуют системе; десять–тридцать строк на сервис — рабочий размер.
- В мере защиты написано «использовать шифрование» и больше ничего: назовите механизм, охват и где он проверяется (например, TLS 1.2+ везде, ключи KMS с ротацией раз в год, проверяется инфраструктурным тестом).
- Модель никто не обновляет: поставьте модель угроз в тот же чек-лист pull request, что и тесты; новая граница или хранилище без изменения модели — незавершённое изменение.

## Первоисточники
- [OWASP: Threat Modeling Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Threat_Modeling_Cheat_Sheet.html) · [OWASP: Threat Modeling](https://owasp.org/www-community/Threat_Modeling)
- [Threat Modeling Manifesto](https://www.threatmodelingmanifesto.org/) · [Microsoft: threat modeling tool and STRIDE](https://learn.microsoft.com/en-us/azure/security/develop/threat-modeling-tool-threats)
- [Adam Shostack: Threat Modeling book resources](https://threatmodelingbook.com/) · [OWASP community page source](https://github.com/OWASP/www-community/blob/master/pages/Threat_Modeling.md)
