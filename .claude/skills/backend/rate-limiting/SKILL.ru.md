---
name: rate-limiting
description: "Проектируйте справедливые лимиты API: алгоритмы token bucket и скользящего окна, ключи по идентичности, атомарные общие счётчики, 429 с точным Retry-After и рекомендации клиентам по повторам."
category: backend
tags: [rate-limiting, api, throttling, token-bucket, redis, backend, resilience, retry-after]
models: [sonnet, opus, gpt-6, gemini-3, glm-5]
version: 1.0.0
created: 2026-12-21
updated: 2026-12-21
language: ru
original: rate-limiting
author: ssrjkk
---

# Ограничение частоты запросов

> Rate limit — это обещание справедливости под нагрузкой. Ошибётесь с ключом, алгоритмом или отказом — и он сам станет генератором инцидентов.

## Быстрый старт
1. Решите, что защищаете и кого ограничиваете: на API-ключ или пользователя, на маршрут, на тариф; IP — только для анонимного трафика.
2. Выберите алгоритм под форму нагрузки: token bucket для всплеска плюс устойчивой скорости, скользящее окно-лог для маленьких точных лимитов вроде входа и OTP.
3. При отказе возвращайте `429` с `Retry-After`, посчитанным из состояния корзины, плюс `RateLimit-Limit`, `RateLimit-Remaining` и `RateLimit-Reset`; держите счётчики атомарными на всех репликах.

## Когда использовать
- Когда открываете API, вход, OTP, регистрацию, поиск, экспорт или вебхук-эндпоинт для недоверенного или общего трафика.
- Когда пакетная задача одного арендатора морит голодом всех остальных, а повторы превращают небольшое замедление в шторм ретраев.
- Когда лимиты существуют только в каждом процессе и добавление реплик молча умножило их.
- Для поведения повторов вебхуков на стороне клиента смотрите `backend/webhooks`; для обработки перегрузки на уровне SRE — `devops/sre-slos`; для злоупотреблений и аутентификации — `security/oauth2-jwt`.

## Лучшие практики
- **Ключ по идентичности, затем по области.** Сначала API-ключ, пользователь или арендатор, затем маршрут или метод, затем тариф. Лимиты только по IP ломают пользователей за NAT и carrier-grade NAT и наказывают общие офисы; IP используйте только для неаутентифицированного трафика как грубый внешний слой. Никогда не выводите ключ из клиентского заголовка, который не проверили.
- **Подбирайте алгоритм под форму.** Token bucket: `capacity` токенов, пополняемых со скоростью `refill_rate` в секунду, — одно число для всплеска, одно для устойчивой скорости, память O(1), гладко для публичных API. Скользящее окно-лог: точный подсчёт в любом окне, память O(limit) — хорошо для маленьких строгих лимитов вроде 5 OTP за 10 минут. Фиксированные окна допускают двойной всплеск на границе; не используйте их для принуждения.
- **Пополняйте лениво и переживайте сбои часов.** Храните токены и время последнего обновления на ключ; пополняйте при обращении как `min(capacity, tokens + max(0, now - last) × refill_rate)`. Метка времени, ушедшая назад, не должна печатать токены. Используйте целые миллисекунды или монотонные часы, чтобы избежать сюрпризов на границе из-за плавающей точки.
- **Делайте решение атомарным.** Корзины внутри процесса умножают лимит на число реплик. Держите счётчики в общем хранилище с атомарной операцией (Redis `INCR` + `EXPIRE`, Lua-скрипт или GCRA) либо примите задокументированный приблизительный лимит с локальной корзиной на инстанс.
- **Отказывайте полезно.** Отвечайте `429 Too Many Requests` с `Retry-After` в целых секундах, округлённых вверх от реального ожидания (`(cost − tokens) / refill_rate`), и заголовками `RateLimit-Limit`, `RateLimit-Remaining`, `RateLimit-Reset`. Точный `Retry-After` позволяет воспитанным клиентам подождать вместо долбёжки.
- **Слои лимитов.** Грубый по IP на краю или в WAF, по ключу на шлюзе, по арендатору и маршруту в приложении; отдельные, более строгие лимиты для аутентификации, OTP и сброса пароля; лимиты по стоимости (взвешенные токены) для дорогих экспортов и поиска.
- **Определите поведение при сбое заранее.** Если хранилище лимитера недоступно: fail-open с грубым локальным лимитом и оповещением сохраняет работу API; fail-closed защищает хрупкий бэкенд. Запишите, что выбрали и почему.
- **Не превращайте лимиты в блокировку аккаунтов.** Атакующий может израсходовать квоту жертвы, угадывая её ключ; держите обнаружение злоупотреблений и временные блокировки отдельно от обычного троттлинга и никогда не блокируйте аккаунты навсегда из-за 429.
- **Скажите клиентам, как повторять.** Экспоненциальная задержка с джиттером на `429` и `503`, уважайте `Retry-After` и прекращайте повторять остальные `4xx`. Документируйте лимиты по тарифам и возвращайте заголовки на каждом ответе, а не только при отказе.

## Зависимости
Python 3.10+ и стандартная библиотека (`collections`) для примера. Для продакшен-счётчиков нужно атомарное общее хранилище вроде Redis; пример выполняется в процессе для наглядности.

## Примеры

Token bucket и скользящее окно-лог, `rate_limit.py`: ленивое пополнение с памятью O(1) на ключ и точный лог окна для маленьких строгих лимитов.

```python
from collections import deque


class TokenBucket:
    """Per-key token bucket with lazy refill: capacity tokens, refill_rate tokens per second."""

    def __init__(self, capacity: int, refill_rate: float) -> None:
        self.capacity = capacity
        self.refill_rate = refill_rate
        self._tokens: dict[str, float] = {}
        self._updated: dict[str, float] = {}

    def allow(self, key: str, now: float, cost: int = 1) -> tuple[bool, float]:
        """Return (allowed, retry_after_seconds); refill happens before the decision."""
        tokens = self._tokens.get(key, float(self.capacity))
        last = self._updated.get(key, now)
        anchor = max(last, now)  # a clock that moves backwards never mints tokens
        tokens = min(self.capacity, tokens + (anchor - last) * self.refill_rate)
        allowed = tokens >= cost
        self._tokens[key] = tokens - cost if allowed else tokens
        self._updated[key] = anchor
        return (True, 0.0) if allowed else (False, round((cost - tokens) / self.refill_rate, 2))


class SlidingWindow:
    """Exact sliding-window log: at most `limit` accepted requests in any window of `seconds`."""

    def __init__(self, limit: int, seconds: float) -> None:
        self.limit = limit
        self.seconds = seconds
        self._hits: dict[str, deque[float]] = {}

    def allow(self, key: str, now: float) -> bool:
        hits = self._hits.setdefault(key, deque())
        while hits and hits[0] <= now - self.seconds:
            hits.popleft()
        if len(hits) >= self.limit:
            return False
        hits.append(now)
        return True


if __name__ == "__main__":
    bucket = TokenBucket(capacity=3, refill_rate=1.0)
    for key, now in [("a", 0.0), ("a", 0.0), ("a", 0.0), ("a", 0.0), ("a", 0.5), ("a", 1.0), ("b", 1.0)]:
        allowed, retry = bucket.allow(key, now)
        print(f"{key} t={now:.1f} allowed={allowed} retry_after={retry}")
    window = SlidingWindow(limit=2, seconds=10.0)
    print("window:", [window.allow("k", t) for t in (0, 1, 9, 10, 11, 20)])
```

Что печатает скрипт: всплеск из трёх проходит, четвёртый и наполовину пополненный пятый отклоняются с точным ожиданием, у второго ключа своя корзина, а окно освобождает слоты ровно на границе.

```text
a t=0.0 allowed=True retry_after=0.0
a t=0.0 allowed=True retry_after=0.0
a t=0.0 allowed=True retry_after=0.0
a t=0.0 allowed=False retry_after=1.0
a t=0.5 allowed=False retry_after=0.5
a t=1.0 allowed=True retry_after=0.0
b t=1.0 allowed=True retry_after=0.0
window: [True, True, False, True, True, True]
```

Выбор алгоритма и что уходит по проводу:

```text
algorithm      burst behaviour                 memory per key    best for
token bucket   burst up to capacity, then rate O(1)              public APIs, per-user quotas, smooth throttling
sliding log    exact count in any window      O(limit)          strict contracts, low limits, login and OTP endpoints
fixed window   double burst at window edges   O(1)              coarse dashboards only; avoid for enforcement

Rejection: HTTP 429, Retry-After: <whole seconds, rounded up>, RateLimit-Limit, RateLimit-Remaining, RateLimit-Reset
Headers on every response, not only on 429; document limits per plan; key = identity first, route second, IP last.
```

Граничные случаи, которые стоит протестировать до релиза:

```text
1. Exactly at capacity: request number capacity + 1 is the first 429, with Retry-After >= 1.
2. Refill math: at half the refill period a request costs one token and reports the remaining half period.
3. Clock: a timestamp earlier than the last update never adds tokens; prefer integer milliseconds or a monotonic clock.
4. Key isolation: tenant B is not affected by tenant A exhausting its bucket.
5. Atomicity: two concurrent requests cannot both spend the last token (use a shared store with an atomic operation).
6. Outage: with the limiter store down the API follows the documented fail-open or fail-closed behaviour and alerts.
```

## По шагам
1. Перечислите эндпоинты, их стоимость и кто их вызывает; назначьте ключ (API-ключ или пользователь, затем маршрут, IP — только для анонимов) и лимит тарифа.
2. Выберите token bucket для всплеска и устойчивой скорости или скользящий лог для маленьких точных лимитов; запишите числа как конфигурацию, а не константы в коде.
3. Реализуйте атомарное решение в общем хранилище; локальный резерв на инстанс держите только как задокументированный грубый слой.
4. Отдавайте заголовки `RateLimit-*` на каждом ответе и `429` с `Retry-After`, посчитанным из реального ожидания.
5. Определите поведение при недоступности хранилища, оповещения о нём и о доле отказов по ключам.
6. Протестируйте перечисленные границы, включая конкурентные запросы и откат часов.
7. Задокументируйте лимиты по тарифам и рекомендации клиентам по повторам (задержка с джиттером, уважение `Retry-After`); пересматривайте лимиты после инцидентов.

## Валидация
- `python rate_limit.py` завершается с кодом 0 и печатает восемь строк выше: три разрешённых запроса, `retry_after=1.0` на четвёртом, `retry_after=0.5` через полсекунды, пополнение на `t=1.0`, изолированную корзину ключа `b` и результат окна `[True, True, False, True, True, True]`.
- `TokenBucket.allow` возвращает `False`, только когда `tokens < cost`, никогда не пополняет сверх `capacity`, не добавляет токены при ходе времени назад и считает `retry_after` как `(cost − tokens) / refill_rate`.
- `SlidingWindow.allow` принимает ровно `limit` запросов внутри любого окна `seconds` и освобождает слот на `now − seconds` включительно.
- Пример работает в процессе: продакшен-проверка должна показать, что общее хранилище делает проверку атомарной на всех репликах, а ответы `429` несут точные заголовки `Retry-After` и `RateLimit-*`.

## Решение проблем
- Лимиты будто умножились после масштабирования: корзины живут в каждом процессе; перенесите счётчики в общее хранилище с атомарным уменьшением или осознанно делите лимит на инстанс.
- Клиенты игнорируют `Retry-After`: он отсутствует, равен нулю или сильно завышен; считайте его из реального дефицита токенов и отправляйте на каждом 429.
- Легитимные пользователи из одного офисного IP заблокированы: для залогиненного трафика перейдите с IP-ключей на ключи по аутентификации, а анонимный IP-слой поднимите.
- Проходит всплеск, хотя лимит низкий: это ёмкость token bucket — уменьшите capacity для строгих лимитов или возьмите скользящий лог.
- Повторы усугубляют перегрузку: добавьте клиентам задержку с джиттером, уважение `Retry-After` и рассмотрите сброс нагрузки до насыщения бэкенда.
- Лимиты скачут около полуночи или при смене часов: фиксированные окна и настенные часы; используйте монотонное время или время хранилища и алгоритмы скользящего окна либо token bucket.
- Сбой хранилища лимитера роняет API: осознанно выберите fail-open с локальным грубым лимитом или fail-closed, оповещайте об условии и задокументируйте выбор.

## Первоисточники
- [RFC 6585: 429 Too Many Requests](https://www.rfc-editor.org/rfc/rfc6585) · [IETF draft: RateLimit header fields for HTTP](https://datatracker.ietf.org/doc/draft-ietf-httpapi-ratelimit-headers/)
- [Token bucket](https://en.wikipedia.org/wiki/Token_bucket) · [Generic cell rate algorithm](https://en.wikipedia.org/wiki/Generic_cell_rate_algorithm)
- [Stripe: rate limits](https://docs.stripe.com/rate-limits) · [NGINX: rate limiting with limit_req](https://blog.nginx.org/blog/rate-limiting-nginx) · [Redis: usage patterns](https://redis.io/docs/latest/develop/use/patterns/)
