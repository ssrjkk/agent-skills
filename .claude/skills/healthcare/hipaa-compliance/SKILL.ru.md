---
name: hipaa-compliance
description: "Реализация соответствия HIPAA в программном обеспечении здравоохранения: защита PHI, контроль доступа, аудит-логирование, шифрование и уведомление о нарушениях. Для безопасности медицинских ИТ."
category: healthcare
tags: [hipaa, compliance, healthcare, security, phi, encryption, audit, access-control]
models: [sonnet, opus, gpt-6, gemini-3, glm-5]
version: "1.1.0"
created: 2026-09-29
updated: 2026-12-13
author: ssrjkk
---
# HIPAA: технические меры и доказательства

Материал помогает планировать инженерные меры и проверки, но не заменяет юридическую оценку и не подтверждает соответствие HIPAA. Применимость зависит от роли организации, отношений с другими сторонами и потоков данных. В примере только вымышленные идентификаторы и нет медицинских сведений.

## Быстрый старт

Нарисуйте потоки данных и сверьтесь с применимыми правилами HHS. Определите, где системы и подрядчики обрабатывают ePHI, кто имеет доступ и как проверяются права и решения. Подтвердите область работ с ответственными за конфиденциальность и безопасность.

## Когда использовать

- При планировании защиты электронных охраняемых медицинских сведений (ePHI) и сборе технических подтверждений.
- Для теста решения по конкретному объекту и формирования события без чувствительного содержимого, но не для подтверждения работы мониторинга или реагирования.

## Порядок работы

1. Учтите системы, журналы, трассировку, выгрузки, резервные копии и подрядчиков. Определите участников и необходимые соглашения вместе со специалистами по конфиденциальности.
2. Документируйте анализ рисков и владельцев мер: идентификация, доступ к конкретным объектам, шифрование и управление ключами, восстановление и пересмотр прав. Не принимайте алгоритмы и интервалы из учебного примера за универсальную норму.
3. Применяйте minimum necessary там, где требуется. HHS описывает исключения, включая некоторые запросы и раскрытия для лечения; не превращайте правовую оценку в обход по одному признаку роли.
4. Защищайте журнал, ограничивайте доступ и определяйте порядок проверки, хранения и эскалации. Сигнал безопасности не равен юридическому выводу об утечке.
5. Хеширование и маскирование идентификаторов не равнозначны обезличиванию по HIPAA. Сверьте два подхода HHS: Expert Determination и Safe Harbor с его условиями.

## Примеры

Сохраните как `audit_policy.py` и `check_policy.py`. В настоящем приложении список разрешений формируется доверенным слоем после аутентификации. В учебном событии только общие поля; атрибуция и проверка производственного аудита требуют отдельной защиты. Пример не заменяет настоящий аудит.

```python
# audit_policy.py
from dataclasses import dataclass


@dataclass(frozen=True)
class AuditDecision:
    operation: str
    allowed: bool
    reason: str


def decide(operation: str, resource: str, grants: frozenset[str]) -> AuditDecision:
    if operation != "read":
        return AuditDecision("unsupported", False, "unsupported-operation")
    if resource not in grants:
        return AuditDecision("read", False, "not-assigned")
    return AuditDecision("read", True, "assigned")
```

```python
# check_policy.py
from dataclasses import asdict
from audit_policy import decide

grants = frozenset({"synthetic-a"})
assert asdict(decide("read", "synthetic-a", grants)) == {
    "operation": "read", "allowed": True, "reason": "assigned",
}
assert decide("read", "synthetic-b", grants).reason == "not-assigned"
assert not decide("read", "synthetic-b", grants).allowed
assert not decide("write", "synthetic-a", grants).allowed
assert not decide("read", "synthetic-a", frozenset()).allowed
```

## Проверка

- Запустите `python check_policy.py`. Разрешённое чтение проходит, другой объект или операция отклоняются. В событии нет идентификаторов и свободного текста.
- На развёрнутой системе отдельно проверьте успешный и отклонённый доступ, отзыв прав, лишние разрешения, видимость журналов, восстановление и уведомления. Успешный тест не подтверждает соответствие правилам.

## Диагностика

- Доступ определяется только ролью: проверяйте объект, контекст, операцию и подтверждённую связь с объектом.
- Исходные данные оказались в журнале: проверьте не только приложение, но и прокси, трассировку, отчёты о сбоях и подрядчиков.
- Появилось предупреждение: сохраните доказательства и передайте уполномоченным специалистам. Само предупреждение не устанавливает факт утечки.

## Источники

- [HHS: обзор Security Rule](https://www.hhs.gov/hipaa/for-professionals/security/laws-regulations/index.html)
- [HHS: принцип minimum necessary](https://www.hhs.gov/hipaa/for-professionals/privacy/guidance/minimum-necessary-requirement/index.html)
- [HHS: методы обезличивания](https://www.hhs.gov/hipaa/for-professionals/special-topics/de-identification/index.html)
- [HHS: правила уведомления об утечках](https://www.hhs.gov/hipaa/for-professionals/breach-notification/index.html)
