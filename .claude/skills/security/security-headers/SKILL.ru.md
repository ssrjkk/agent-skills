---
name: security-headers
description: "Проверьте HTTP-заголовки ответа и Content Security Policy сайта: обязательные заголовки, строгий CSP, CORS и флаги cookie с повторяемой проверкой заголовков."
category: security
tags: [security, headers, csp, hsts, cookies, cors, http, audit]
models: [sonnet, opus, gpt-6, gemini-3, glm-5]
version: 1.0.0
created: 2026-12-21
updated: 2026-12-21
language: ru
original: security-headers
author: ssrjkk
---

# Заголовки безопасности

> Заголовки — дешёвая половина эшелонированной защиты: несколько строк конфигурации убирают целые классы атак — если они действительно строгие и действительно отправляются.

## Быстрый старт
1. Снимите реальные заголовки ответа (`curl -sI https://example.com/`) в `headers.txt`; не проверяйте конфиг middleware вместо ответа.
2. Запустите аудит заголовков из раздела «Примеры»; почините отсутствующие заголовки, короткий HSTS, слабую referrer policy, дыры в CSP, всеядный CORS и флаги cookie.
3. Внедряйте CSP сначала как `Content-Security-Policy-Report-Only`, прочитайте отчёты, затем переключите на принудительный режим и держите аудит в CI.

## Когда использовать
- Перед запуском сайта или после добавления CDN, обратного прокси, платёжного виджета или стороннего скрипта, которые могут изменить заголовки ответа.
- Когда пентест или баг-баунти сообщает об отсутствии CSP, слабом HSTS или cookie без флагов.
- Когда укрепляете API: политика CORS, флаги cookie и заголовки для JSON-ответов не меньше, чем для HTML.
- Для более широкого чек-листа приложения используйте `security/owasp-web-security`; для сценариев аутентификации — `security/oauth2-jwt`.

## Лучшие практики
- **Проверяйте ответ, а не намерение.** Прокси, балансировщики и CDN могут выкинуть или переписать заголовки; снимайте реальный ответ через `curl -sI` или DevTools для каждого хоста, схемы и окружения.
- **Базовый набор для HTML-ответов.** `Content-Security-Policy`, `Strict-Transport-Security: max-age=31536000; includeSubDomains`, `X-Content-Type-Options: nosniff`, `Referrer-Policy: strict-origin-when-cross-origin` (или строже), `Permissions-Policy` с запретом неиспользуемых возможностей, `Cross-Origin-Opener-Policy: same-origin`. Добавьте `Cross-Origin-Resource-Policy: same-origin`, если кросс-доменное встраивание не требуется.
- **CSP начинается со строгой политики.** `default-src 'self'` как запасной вариант; никаких `'unsafe-inline'` и `'unsafe-eval'` в `script-src` — nonce или хеши для действительно нужных inline-скриптов; никаких `*` и голых `https:` в источниках скриптов; `object-src 'none'`, `base-uri 'self'` или `'none'`, `frame-ancestors 'none'` или `'self'`, `form-action 'self'`, `upgrade-insecure-requests`. `frame-ancestors` заменяет `X-Frame-Options`, который остаётся только для старых клиентов.
- **Внедряйте CSP в два шага.** Отправьте `Content-Security-Policy-Report-Only` с `report-to`/`report-uri`, соберите нарушения с реальных страниц, поправьте политику и включите принудительный режим. Эндпоинт отчётов держите и в продакшене, чтобы замечать поломки.
- **HSTS на год и дольше.** Только когда HTTPS работает на всех поддоменах: `max-age=31536000; includeSubDomains`; `preload` добавляйте, только если готовы к обязательствам. Короткий max-age почти никого не защищает.
- **Cookie несут флаги.** Сессионные cookie: `Secure; HttpOnly; SameSite=Lax` (или `Strict`). Читаемые клиентом настройки: `Secure; SameSite=Lax`, HttpOnly не обязателен. Никогда `SameSite=None` без `Secure`; никогда токены сессии в `localStorage`, если подходит HttpOnly-cookie.
- **CORS — это allowlist.** Никогда `Access-Control-Allow-Origin: *` вместе с credentials или на аутентифицированных ответах; отражайте только точные origin из allowlist и ставьте `Vary: Origin`.
- **Не рекламируйте версии.** Уберите `X-Powered-By` и версии в `Server`; держите информацию, нужную атакующему, подальше от каждого ответа.
- **Заголовки не заменяют валидацию ввода.** Они уменьшают последствия (XSS, кликджекинг, sniffing, downgrade) и никогда не чинят инъекции, сломанную авторизацию или утёкшие секреты.

## Зависимости
`curl` или DevTools браузера, чтобы снять реальные ответы. Для аудита нужен Python 3.10+ и никаких пакетов.

## Примеры

Аудит читает сохранённый блок заголовков ответа (`curl -sI URL > headers.txt`) и завершается с кодом 1 на каждой найденной проблеме:

```python
from pathlib import Path
import re
import sys

REQUIRED = (
    ("content-security-policy", "add a restrictive Content-Security-Policy"),
    ("strict-transport-security", "add HSTS with at least one year max-age"),
    ("x-content-type-options", "set X-Content-Type-Options: nosniff"),
    ("referrer-policy", "set an explicit Referrer-Policy"),
    ("permissions-policy", "set Permissions-Policy to disable unused features"),
    ("cross-origin-opener-policy", "set Cross-Origin-Opener-Policy: same-origin"),
)
WEAK_REFERRER = {"", "unsafe-url", "no-referrer-when-downgrade"}
SESSION_COOKIE = re.compile(r"(sess|sid|token|auth|login|remember)", re.I)


def parse(text: str) -> tuple[dict[str, str], list[str]]:
    headers: dict[str, str] = {}
    cookies: list[str] = []
    for line in text.splitlines():
        if ":" not in line or line.startswith(("HTTP/", "#")):
            continue
        name, value = line.split(":", 1)
        key = name.strip().lower()
        if key == "set-cookie":
            cookies.append(value.strip())
        else:
            headers[key] = value.strip()
    return headers, cookies


def max_age(value: str) -> int:
    match = re.search(r"max-age=(\d+)", value, re.I)
    return int(match.group(1)) if match else 0


def csp_directives(policy: str) -> dict[str, str]:
    directives: dict[str, str] = {}
    for part in policy.split(";"):
        tokens = part.split()
        if tokens:
            directives[tokens[0].lower()] = " ".join(tokens[1:]).lower()
    return directives


def audit(headers: dict[str, str], cookies: list[str] | None = None, authenticated: bool = True) -> list[str]:
    problems: list[str] = []
    for name, hint in REQUIRED:
        if not headers.get(name, "").strip():
            problems.append(f"missing-header {name}: {hint}")
    xcto = headers.get("x-content-type-options", "")
    if xcto and xcto.lower() != "nosniff":
        problems.append("x-content-type-options: must be nosniff")
    hsts = headers.get("strict-transport-security", "")
    if hsts and max_age(hsts) < 31536000:
        problems.append(f"hsts-max-age: max-age is {max_age(hsts)} seconds; use at least 31536000")
    referrer = headers.get("referrer-policy", "").lower()
    if referrer and referrer in WEAK_REFERRER:
        problems.append(f"weak-referrer-policy: {referrer}")
    policy = headers.get("content-security-policy", "")
    if policy:
        directives = csp_directives(policy)
        script = directives.get("script-src", directives.get("default-src", ""))
        if "default-src" not in directives:
            problems.append("csp-default-src: add default-src 'self' as the fallback")
        if "'unsafe-inline'" in script or "'unsafe-eval'" in script:
            problems.append("csp-unsafe-script: replace 'unsafe-inline' and 'unsafe-eval' with nonces or hashes")
        if "*" in script.split() or "https:" in script.split():
            problems.append("csp-wildcard-script: list explicit script origins instead of * or https:")
        if directives.get("object-src") != "'none'":
            problems.append("csp-object-src: set object-src 'none'")
        if "frame-ancestors" not in directives:
            problems.append("csp-frame-ancestors: add frame-ancestors 'none' or 'self'")
        if "base-uri" not in directives:
            problems.append("csp-base-uri: add base-uri 'self' or 'none'")
    if "x-powered-by" in headers:
        problems.append("info-leak: remove X-Powered-By")
    server = headers.get("server", "")
    if server and re.search(r"\d", server):
        problems.append(f"info-leak: hide the server version in Server: {server}")
    origin = headers.get("access-control-allow-origin", "")
    credentials = headers.get("access-control-allow-credentials", "").lower() == "true"
    if origin == "*" and (credentials or authenticated):
        problems.append("cors-wildcard: do not combine Access-Control-Allow-Origin: * with credentials or authenticated responses")
    for cookie in cookies or []:
        name = cookie.split("=", 1)[0].strip()
        attributes = {part.strip().split("=", 1)[0].lower() for part in cookie.split(";")[1:]}
        if "secure" not in attributes:
            problems.append(f"cookie-secure: {name} is missing Secure")
        if "samesite" not in attributes:
            problems.append(f"cookie-samesite: {name} is missing SameSite=Lax or Strict")
        if SESSION_COOKIE.search(name) and "httponly" not in attributes:
            problems.append(f"cookie-httponly: session cookie {name} is missing HttpOnly")
    return problems


if __name__ == "__main__":
    text = Path(sys.argv[1]).read_text(encoding="utf-8")
    headers, cookies = parse(text)
    problems = audit(headers, cookies)
    print("\n".join(problems) if problems else "Headers OK")
    raise SystemExit(1 if problems else 0)
```

Слабый ответ (`headers-weak.txt`): 15 проблем, включая отсутствующие заголовки, HSTS на час, небезопасный CSP, CORS с wildcard и сессионную cookie без флагов.

```text
HTTP/1.1 200 OK
Content-Type: text/html; charset=utf-8
Server: nginx/1.18.0
X-Powered-By: Express
Referrer-Policy: unsafe-url
Strict-Transport-Security: max-age=3600
Content-Security-Policy: default-src 'self'; script-src 'self' 'unsafe-inline' https:; frame-ancestors 'self'
Access-Control-Allow-Origin: *
Access-Control-Allow-Credentials: true
Set-Cookie: session=abc123; Path=/
```

Укреплённый ответ (`headers-strong.txt`) проходит все проверки:

```text
HTTP/1.1 200 OK
Content-Type: text/html; charset=utf-8
Content-Security-Policy: default-src 'self'; script-src 'self' 'nonce-r4nd0m'; style-src 'self'; img-src 'self' data:; connect-src 'self'; object-src 'none'; base-uri 'self'; form-action 'self'; frame-ancestors 'none'; upgrade-insecure-requests
Strict-Transport-Security: max-age=31536000; includeSubDomains
X-Content-Type-Options: nosniff
Referrer-Policy: strict-origin-when-cross-origin
Permissions-Policy: camera=(), microphone=(), geolocation=(), payment=()
Cross-Origin-Opener-Policy: same-origin
Cross-Origin-Resource-Policy: same-origin
Set-Cookie: session=r4nd0m; Path=/; Secure; HttpOnly; SameSite=Lax
Set-Cookie: theme=dark; Path=/; Secure; SameSite=Lax
```

Директивы CSP, с которых стоит начать:

```text
directive        what it limits                              safe starting value
default-src      everything not listed below                 'self'
script-src       JavaScript sources; nonces or hashes        'self' 'nonce-<random>'
style-src        stylesheets                                 'self'
img-src          images                                      'self' data:
connect-src      fetch, XHR, WebSocket                       'self'
object-src       plugins and <object>                        'none'
base-uri         <base> hijacking                            'self' or 'none'
form-action      where forms may submit                      'self'
frame-ancestors  who may embed this page                     'none' or 'self'
Roll out Content-Security-Policy-Report-Only first, read the reports, then enforce.
```

## По шагам
1. Снимите заголовки через `curl -sI` для каждого хоста, схемы и окружения: apex, `www`, приложение, API, статика, за каждым CDN.
2. Прогоните аудит по каждому ответу и сгруппируйте находки по заголовкам; сначала почините отсутствующий базовый набор.
3. Поднимите HSTS до года с `includeSubDomains`, когда все поддомены отдают HTTPS; не добавляйте `preload` сгоряча.
4. Соберите CSP по реальному списку ресурсов; замените inline-скрипты на nonce или хеши и отдайте политику в режиме report-only.
5. Прочитайте отчёты по реальному трафику, сузьте исключения, затем переключитесь на `Content-Security-Policy` и оставьте эндпоинт отчётов.
6. Почините cookie (Secure, HttpOnly для сессий, SameSite) и CORS (точные origin, `Vary: Origin`, никакого wildcard с credentials).
7. Уберите баннеры версий и добавьте аудит в расписание или CI; перезапускайте после каждого изменения прокси или CDN.

## Валидация
- Аудит завершается с кодом 1 на слабом ответе и перечисляет `missing-header`, `hsts-max-age`, `weak-referrer-policy`, `csp-unsafe-script`, `csp-wildcard-script`, `csp-object-src`, `csp-base-uri`, `info-leak`, `cors-wildcard`, `cookie-secure`, `cookie-samesite` и `cookie-httponly`.
- Аудит завершается с кодом 0 и `Headers OK` на укреплённом ответе; читаемая клиентом cookie `theme` без HttpOnly проходит, а сессионная cookie `session` без HttpOnly помечается.
- Снятые заголовки взяты из задеплоенного ответа, а не только из локального middleware; отчёт называет хост, окружение и дату съёма.
- Проверка покрывает распространённые заголовки и cookie; это не вычислитель CSP, не пентест и не доказательство того, что приложение корректно валидирует ввод и авторизует запросы.

## Решение проблем
- Заголовок задан в приложении, но пропал в продакшене: прокси или CDN вырезает или переопределяет его; чините на самом внешнем слое, который реально отправляет ответ.
- CSP ломает страницу в принудительном режиме: сравните нарушения report-only с политикой, добавьте nonce или хеши для легитимных inline-скриптов и не расширяйте весь `script-src`.
- Стороннему виджету нужен `'unsafe-inline'`: изолируйте его на отдельном маршруте или в iframe либо замените; не ослабляйте политику всего сайта.
- Браузеры игнорируют HSTS: он действует только по HTTPS; сначала почините сертификат и редиректы, потом поднимайте max-age.
- Вход ломается после `SameSite=Strict`: используйте `Lax` для сессионных cookie, которые должны переживать переход по ссылке из письма.
- `Access-Control-Allow-Origin: *` помечается на публичном API: если эндпоинт действительно анонимный и без credentials, задокументируйте исключение и передайте `authenticated=False`; никогда не ослабляйте его на аутентифицированных маршрутах.

## Первоисточники
- [OWASP: HTTP Security Response Headers Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/HTTP_Headers_Cheat_Sheet.html) · [OWASP: Content Security Policy Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Content_Security_Policy_Cheat_Sheet.html)
- [W3C: Content Security Policy Level 3](https://www.w3.org/TR/CSP3/) · [RFC 6797: HTTP Strict Transport Security](https://www.rfc-editor.org/rfc/rfc6797)
- [MDN: Content Security Policy](https://developer.mozilla.org/en-US/docs/Web/HTTP/Guides/CSP) · [MDN: Strict-Transport-Security](https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/Strict-Transport-Security) · [MDN: X-Content-Type-Options](https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/X-Content-Type-Options)
- [MDN: Referrer-Policy](https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/Referrer-Policy) · [MDN: Permissions-Policy](https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/Permissions-Policy) · [MDN: Cross-Origin-Opener-Policy](https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/Cross-Origin-Opener-Policy) · [MDN: Set-Cookie](https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/Set-Cookie)
