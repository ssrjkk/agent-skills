---
name: webhooks
description: "Доставляйте и проверяйте вебхуки безопасно: HMAC-подписи с допуском по времени, ротация секретов, идемпотентные получатели, политика повторов с полным джиттером и путь в dead-letter."
category: backend
tags: [webhooks, hmac, signatures, idempotency, retries, backend, security, integration]
models: [sonnet, opus, gpt-6, gemini-3, glm-5]
version: 1.0.0
created: 2026-12-21
updated: 2026-12-21
language: ru
original: webhooks
author: ssrjkk
---

# Вебхуки

> Вебхук — это неаутентифицированный HTTP-запрос, пока вы не докажете обратное; и он придёт дважды, с опозданием и не по порядку.

## Быстрый старт
1. Подписывайте каждую доставку: HMAC-SHA256 по `timestamp + "." + raw_body`, в заголовке `X-Webhook-Signature: v1=<hex>` рядом с `X-Webhook-Timestamp` и `X-Webhook-Id`.
2. На получателе проверяйте подпись за константное время по сырым байтам, отклоняйте метки времени вне короткого допуска и дедуплицируйте по id события до любой работы.
3. На отправителе повторяйте только повторяемые сбои с экспоненциальной задержкой и полным джиттером, а исчерпавшие попытки доставки отправляйте в dead-letter с оповещением и ручным повтором.

## Когда использовать
- Когда интегрируете две системы событиями: платежи, счета, заказы, жизненный цикл пользователя, результаты CI.
- Когда получатель должен решить, действительно ли запрос пришёл от отправителя и не является ли повтором.
- Когда отправитель повторяет доставку, а обработчик ещё не идемпотентен, или когда неудачные доставки исчезают бесследно.
- Для аутентификации запросов пользовательскими токенами смотрите `security/oauth2-jwt`; для проектирования исходящего API — `backend/rest-api-design`; для хранения ключей подписи — `security/secrets-management`.

## Лучшие практики
- **Подписывайте сырые байты и метку времени.** Считайте `HMAC-SHA256(secret, "{timestamp}.{raw_body}")` до разбора JSON и передавайте оба значения в заголовках. Подпись только разобранного payload теряет канонизацию; подпись без метки времени позволяет повторять старую доставку вечно.
- **Проверяйте за константное время и с допуском.** Сравнивайте дайджесты через `hmac.compare_digest`, а не `==`. Отклоняйте метки времени дальше небольшого окна (например, пять минут) от ваших часов; держите серверы на NTP. Возвращайте `401` при плохой подписи и `400` при устаревшем или некорректном заголовке.
- **Делайте секреты ротируемыми.** Дайте каждому эндпоинту длинный случайный секрет, во время ротации отправляйте обе активные подписи (`X-Webhook-Signature: v1=<old> v1=<new>`), пусть получатель принимает любое валидное значение `v1`, затем выведите старый секрет. Никогда не кладите секреты в URL, query-строку или логи.
- **Проектируйте под доставку «хотя бы раз».** Получатели обязаны быть идемпотентными: храните обработанные `X-Webhook-Id` (уникальное ограничение или таблица дедупликации с TTL), на дубликаты отвечайте `2xx` без повторных побочных эффектов и терпите события не по порядку, используя метки времени или номера версий.
- **Подтверждайте быстро, обрабатывайте асинхронно.** Проверьте, поставьте в очередь и верните `2xx` за короткий таймаут; работу делайте в воркере. Обработчик, выполняющий медленную работу до ответа, вызывает таймауты и повторные доставки.
- **Считайте payload подсказкой.** Для чувствительных действий (возвраты, смена прав, удаления) подтверждайте новое состояние, запросив ресурс по id в API отправителя; не доверяйте суммам, статусам и личностям из тела.
- **Повторяйте только то, что может завершиться успехом.** Используйте экспоненциальную задержку с полным джиттером (`random(0, min(cap, base × 2^attempt))`, base около 10 с, cap около 1 ч, 5–8 попыток), уважайте `Retry-After` для `429`/`503`, остальные `4xx` — постоянный сбой, остановитесь. Случайный джиттер предотвращает штормы повторов.
- **Держите путь в dead-letter.** После последней попытки переносите доставку в dead-letter очередь или таблицу с последним ответом, оповещайте владельца эндпоинта и давайте ручной повтор по id события. Тихие потери — это когда счета перестают синхронизироваться на месяц.
- **Версионируйте контракт событий.** Передавайте `id`, `type`, `api_version`, `created_at` и `data`; добавляйте поля совместимо, никогда не меняйте смысл существующих, а потребители игнорируют неизвестные поля.
- **Тестируйте неудобные пути.** Повторите старую метку времени, измените один байт тела, отправьте одно событие дважды, ротируйте секрет, верните `500`, затем `200` и убедитесь, что получатель выполнил побочный эффект ровно один раз.

## Зависимости
Для примера нужен Python 3.10+ и стандартная библиотека (`hmac`, `hashlib`, `random`). Без пакетов и сети. Стороне отправителя нужен HTTPS-эндпоинт, отвечающий кодами статуса.

## Примеры

Формат одной доставки по проводу:

```text
POST /hooks/invoices HTTP/1.1
Content-Type: application/json
User-Agent: Acme-Webhooks/1.0
X-Webhook-Id: evt_01J8Z3
X-Webhook-Timestamp: 1800000000
X-Webhook-Signature: v1=<hex HMAC-SHA256 of "1800000000.{raw body}">

{"id":"evt_01J8Z3","type":"invoice.paid","api_version":"2026-12-01","created_at":"2026-12-21T09:40:00Z","data":{"invoice_id":"inv_42"}}
```

Помощники подписи и повторов, `webhook_security.py`: проверка принимает любую валидную подпись `v1` (для ротации секрета), политика повторов оставляет постоянные сбои постоянными, а задержка использует полный джиттер.

```python
import hashlib
import hmac
import random


def sign(secret: str, timestamp: int, body: bytes) -> str:
    """Sign the timestamp and the raw request body so neither can be swapped."""
    message = f"{timestamp}.".encode() + body
    return "v1=" + hmac.new(secret.encode(), message, hashlib.sha256).hexdigest()


def verify(secret: str, timestamp: str, signature: str, body: bytes, now: int, tolerance: int = 300) -> bool:
    """Accept a signature for this secret, a fresh timestamp and the exact body (any v1 signature, for rotation)."""
    if not timestamp.isdigit() or abs(now - int(timestamp)) > tolerance:
        return False
    expected = sign(secret, int(timestamp), body).removeprefix("v1=")
    candidates = [part.strip().removeprefix("v1=") for part in signature.split() if part.strip().startswith("v1=")]
    return any(hmac.compare_digest(expected, candidate) for candidate in candidates)


def should_retry(status: int) -> bool:
    """Retry timeouts, rate limits and server errors; treat other 4xx responses as permanent failures."""
    return status in (408, 429) or status >= 500


def retry_delays(attempts: int, base: float = 10.0, cap: float = 3600.0, seed: int = 0) -> list[float]:
    """Full-jitter exponential backoff: a random delay between 0 and min(cap, base * 2**attempt)."""
    rng = random.Random(seed)
    return [round(rng.uniform(0, min(cap, base * 2 ** attempt)), 1) for attempt in range(attempts)]


if __name__ == "__main__":
    secret, body, now = "whsec_demo", b'{"id":"evt_1","type":"invoice.paid"}', 1_800_000_000
    header = sign(secret, now, body)
    print("valid:", verify(secret, str(now), header, body, now))
    print("tampered body:", verify(secret, str(now), header, body + b" ", now))
    print("stale timestamp:", verify(secret, str(now - 301), sign(secret, now - 301, body), body, now))
    print("rotating:", verify("whsec_new", str(now), sign("whsec_old", now, body) + " " + sign("whsec_new", now, body), body, now))
    print("retry delays:", ", ".join(f"{delay:.1f}s" for delay in retry_delays(4, seed=7)))
    print("retry statuses:", {status: should_retry(status) for status in (200, 400, 408, 429, 500, 503)})
```

Политика повторов за `should_retry` и `retry_delays`:

```text
response            action
2xx                 delivered; record the result and stop
408, 429, 5xx       retry with exponential backoff and full jitter (base 10 s, cap 1 h, 5-8 attempts)
other 4xx           permanent failure: fix the endpoint or the payload, do not retry
timeouts, resets    treated like 5xx
after last attempt  move to the dead-letter queue, alert the owner, allow manual replay by event id
Retry-After header  honour it for 429 and 503 before the next attempt
```

Что печатает скрипт при запуске как есть (`python webhook_security.py`):

```text
valid: True
tampered body: False
stale timestamp: False
rotating: True
retry delays: 3.2s, 3.0s, 26.0s, 5.8s
retry statuses: {200: False, 400: False, 408: True, 429: True, 500: True, 503: True}
```

## По шагам
1. Определите конверт события (`id`, `type`, `api_version`, `created_at`, `data`) и запишите его как контракт.
2. На отправителе: сгенерируйте длинный случайный секрет на эндпоинт, подписывайте `timestamp.body`, прикладывайте три заголовка и отправляйте JSON только по HTTPS.
3. На получателе: читайте сырое тело до разбора, проверяйте подпись и допуск метки времени, на сбой возвращайте `401`/`400` и логируйте id события без секретов.
4. Добавьте идемпотентность: вставляйте id события в таблицу дедупликации в той же транзакции, что и побочный эффект; дубликаты возвращают `200` и ничего не меняют.
5. Ставьте принятые события в очередь и возвращайте `2xx` быстро; обрабатывайте в воркере со своими повторами для сбоев ниже по потоку.
6. Реализуйте повторы отправителя с полным джиттером и поддержкой `Retry-After`; останавливайтесь на постоянных `4xx`; исчерпавшие попытки доставки отправляйте в dead-letter и оповещайте.
7. Ротируйте секреты двойной подписью; до запуска отрепетируйте в тестах повтор, подмену тела, дубликат и сценарий `500 → 200`.

## Валидация
- `python webhook_security.py` завершается с кодом 0 и печатает `valid: True`, `tampered body: False`, `stale timestamp: False`, `rotating: True`, джиттер-задержки и карту статусов `{200: False, 400: False, 408: True, 429: True, 500: True, 503: True}`.
- `verify` принимает подпись, когда метка времени ровно на границе допуска, и отклоняет её на секунду дальше; отклоняет нечисловые метки времени и подписи с неизвестным префиксом версии.
- Тест получателя отправляет один id события дважды и проверяет, что побочный эффект выполнен один раз; подменённое тело и повтор старой метки времени оба дают `401`/`400`.
- `retry_delays` детерминирован при фиксированном seed, лежит в `[0, min(cap, base × 2^attempt)]` и никогда не превышает cap.
- Помощники покрывают подпись, проверку и классификацию повторов; очереди доставки, dead-letter хранилище и хранение секретов — интеграционная работа, которую нужно тестировать в целевой системе.

## Решение проблем
- Подписи никогда не совпадают: подписывайте ровно те сырые байты, что отправляете, а не пересериализованный JSON; проверьте, что строка метки времени в заголовке та же, что в подписанном сообщении.
- Прокси меняет тело: проверяйте до любого middleware, которое переписывает или разбирает payload, либо отключите трансформацию на этом маршруте.
- Валидные доставки отклоняются после скачка часов: синхронизируйте серверы по NTP и держите допуск в несколько минут, а не секунд; отклоняйте только явно устаревшие метки.
- Повторы добивают и так перегруженный эндпоинт: добавьте полный джиттер и cap, уважайте `Retry-After` и отступайте по эндпоинту, а не глобально по всем клиентам.
- Одно событие обрабатывается дважды: проверка дедупликации и побочный эффект не атомарны; положите оба в одну транзакцию с уникальным ограничением на id события.
- URL вебхука утёк и приходят поддельные события: подписи останавливают подделки; ротируйте секрет, проверяйте источник отправителя и никогда не полагайтесь только на секретность URL.
- Доставки исчезают без оповещений: добавьте dead-letter очередь, алерт на её глубину и инструмент повтора по id события.

## Первоисточники
- [Standard Webhooks specification](https://github.com/standard-webhooks/standard-webhooks/blob/main/spec/standard-webhooks.md) · [Standard Webhooks](https://www.standardwebhooks.com/)
- [Stripe: webhooks and signature verification](https://docs.stripe.com/webhooks) · [GitHub: validating webhook deliveries](https://docs.github.com/en/webhooks/using-webhooks/validating-webhook-deliveries) · [GitHub: best practices for using webhooks](https://docs.github.com/en/webhooks/using-webhooks/best-practices-for-using-webhooks)
- [Python hmac: compare_digest](https://docs.python.org/3/library/hmac.html)
