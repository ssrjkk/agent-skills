---
name: oauth2-jwt
description: "Используйте готового поставщика идентификации и проверяйте контракт токена доступа API поддерживаемой библиотекой."
category: security
tags: [oauth2-jwt, security, russian]
models: [sonnet, opus]
version: 1.1.0
language: ru
original: oauth2-jwt
---
# OAuth 2.0, OpenID Connect и JWT

## Когда использовать

- Делегированный доступ к API через OAuth 2.0 и вход через OpenID Connect. Сам OAuth не протокол идентификации.
- Токен доступа может быть непрозрачным. Сверьте формат и контракт поставщика до выбора JWT.

## Зависимости

```bash
python -m pip install PyJWT==2.15.1
```

## Быстрый старт

Сохраните как `demo.py` и запустите команду ниже.

```python
from datetime import datetime, timedelta, timezone
from secrets import token_bytes

import jwt

# Offline fixture only: production verifiers use issuer-managed trust material.
key = token_bytes(32)
issuer = "https://issuer.example"
audience = "reports-api"
now = datetime.now(timezone.utc)
token = jwt.encode(
    {"iss": issuer, "aud": audience, "sub": "user-42",
     "iat": now, "exp": now + timedelta(minutes=5)},
    key,
    algorithm="HS256",
)

claims = jwt.decode(
    token,
    key,
    algorithms=["HS256"],
    issuer=issuer,
    audience=audience,
    options={"require": ["iss", "aud", "sub", "iat", "exp"]},
)
assert claims["sub"] == "user-42"
assert jwt.__version__ == "2.15.1"
print("JWT verification OK")
```

```bash
python demo.py
```

## Примеры

```text
API: проверяет токен доступа для установленного издателя и этого API, затем применяет свою политику.
Клиент: получает идентичность через OpenID Connect.
Локально: HS256 со случайным ключом процесса, не рекомендация общего симметричного ключа для продакшена.
```

## Пошагово

1. Используйте SDK поставщика и authorization code flow с PKCE (S256). Зарегистрируйте точные redirect URI. Проверки транзакции и OIDC делегируйте зрелой библиотеке.
2. ID-токен предназначен для идентификации в клиенте, не для доступа к API. Для JWT настройте доверенного издателя, источник ключей, разрешённые алгоритмы, аудиторию и требования профиля токена.
3. Получайте ключи из доверенной конфигурации издателя и соблюдайте правила их смены. Не выбирайте алгоритм или источник доверия из входного токена. Непрозрачные токены проверяйте способом поставщика.
4. Спланируйте срок и отзыв refresh-токенов. RFC 9700 требует для публичных клиентов sender-constrained refresh tokens или их ротацию. Проверяйте право на конкретный ресурс отдельно.

## Проверка

- Локальный пример проверяет подпись и claims краткоживущего токена с PyJWT 2.15.1.
- Отдельно испытайте реального поставщика, ключи окружений, сроки, ротацию и права на объекты. Сетевой OAuth-процесс не запускается.

## Устранение неполадок

- Токен не принимается: сравните тип, issuer, audience и окружение ключей с контрактом API.
- Не ослабляйте проверку, чтобы скрыть ошибку конфигурации.

## Первоисточники

- [IETF RFC 9700: OAuth 2.0 Security BCP](https://www.rfc-editor.org/rfc/rfc9700.html)
- [IETF RFC 8725: JWT Security BCP](https://www.rfc-editor.org/rfc/rfc8725.html)
- [OpenID Connect Core](https://openid.net/specs/openid-connect-core-1_0.html)
- [PyJWT API](https://pyjwt.readthedocs.io/en/stable/api.html)
