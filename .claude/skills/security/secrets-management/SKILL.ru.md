---
name: secrets-management
description: "Управляйте учётными данными через ограниченные идентичности, проверяемую ротацию и безопасную конфигурацию."
category: security
tags: [secrets-management, security, russian]
models: [sonnet, opus]
version: 1.1.0
language: ru
original: secrets-management
author: ssrjkk
---
# Управление секретами

## Когда использовать

- Добавление или ревью ключей API, сервисных учётных данных и идентичности развёртывания.
- Пример проверяет наличие конфигурации и не обращается к рабочему секрету.

## Зависимости

```bash
python --version
```

## Быстрый старт

Сохраните как `demo.py` и запустите команду ниже.

```python
from collections.abc import Mapping

def read_required_secret(settings: Mapping[str, str], name: str) -> str:
    value = settings.get(name)
    if value is None or not value.strip():
        raise RuntimeError(f"Required configuration is missing: {name}")
    return value

# Test fixtures only; never log the returned value.
key_name = "REPORTS_SERVICE_TOKEN"
fixture = "fixture-only"
assert read_required_secret({key_name: fixture}, key_name) == fixture
for settings in ({}, {key_name: " "}):
    try:
        read_required_secret(settings, key_name)
    except RuntimeError as error:
        assert str(error) == f"Required configuration is missing: {key_name}"
    else:
        raise AssertionError("Missing configuration should stop startup")
print("Secret configuration contract OK")
```

```bash
python demo.py
```

## Примеры

```text
Реестр: владелец, сервис, область доступа, окружение, срок, порядок ротации, дата проверки.
Храните идентификатор секрета, а не значение.
```

## Пошагово

1. Где возможно, используйте управляемую идентичность рабочей нагрузки и короткие сроки жизни. Иначе применяйте доверенное хранилище с минимальными правами и разделением окружений.
2. Выберите канал передачи с учётом платформы: переменная окружения передаёт значение, но не заменяет хранилище. Не помещайте значения в исходники, фронтенд-сборки, образы, аргументы команд и журналы.
3. При плановой ротации выпустите замену, переключите потребителей, проверьте работу и по готовности отзовите прежние данные. При компрометации следуйте плану реагирования, не ждите плановой ротации.
4. Добавьте сканирование и редактирование чувствительных данных. Сигнализируйте по метаданным, а не значениям; проверьте исключения и телеметрию.
5. Ограничьте федеративное доверие CI целевыми репозиториями, ветками или окружениями, аудиторией и правами.

## Проверка

- Пример покрывает переданное, отсутствующее и пустое значение. В вывод попадает только результат проверки.
- Реальные права, сроки и отзыв проверяйте отдельно на согласованных тестовых данных. Хранилище, CI и ротация здесь не запускаются.

## Устранение неполадок

- Конфигурация отсутствует: сверьте идентификатор секрета и права рабочей нагрузки, не печатайте значение.
- Ротация зависла: выясните потребителей и версии по метаданным, затем действуйте по процедуре отката или срочного отзыва.

## Первоисточники

- [OWASP Secrets Management Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Secrets_Management_Cheat_Sheet.html)
- [GitHub Actions: OIDC](https://docs.github.com/en/actions/concepts/security/openid-connect)
