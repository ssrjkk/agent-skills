---
name: idempotency-keys
description: "Делайте повторные записи безопасными с ключами идемпотентности: отпечаток запроса, сохранённые ответы, конфликты 409 in-flight и 422 при повторе, TTL 24 часа и хранилище с исходами fresh, replay и conflict."
category: backend
tags: [idempotency, api, retries, payments, idempotency-key, reliability, backend, rest]
models: [sonnet, opus, gpt-6, gemini-3, glm-5]
version: 1.0.0
created: 2026-12-21
updated: 2026-12-21
language: ru
original: idempotency-keys
author: ssrjkk
---

# Ключи идемпотентности

> Таймаут — не ошибка, а неизвестность. Ключи идемпотентности превращают вопрос «прошёл ли мой платёж?» в безопасный повтор, который возвращает тот же ответ.

## Быстрый старт
1. Принимайте заголовок запроса `Idempotency-Key` на каждой неидемпотентной записи (платёж, заказ, возврат, бронирование): UUIDv4 от клиента, один ключ на логическую операцию, повторно используется только при повторе той же операции.
2. До запуска обработчика ищите ключ в общем атомарном хранилище вместе с отпечатком запроса: записи нет → сохраните `in_flight` и запускайте; тот же отпечаток и `done` → повторите сохранённый ответ; `in_flight` → `409 Conflict`; другой отпечаток → `422 Unprocessable Content`.
3. Храните результат под ключом с TTL (24 часа, как у Stripe), возвращайте его клиенту, а в продакшене фиксируйте побочный эффект и сохранённый результат атомарно.

## Когда использовать
- Эндпоинты платежей, заказов, возвратов, переводов, бронирований или провижининга, где повторное выполнение стоит денег, дважды занимает ресурс или запускает вторую отправку.
- Любой POST, который мобильный SDK, API-шлюз, балансировщик или фоновая задача может автоматически повторить после таймаута или обрыва соединения.
- Как сторона-отправитель доставки вебхуков (получателям тоже нужна дедупликация; см. `backend/webhooks`).
- Не замена операциям, которые уже идемпотентны: `GET`, `HEAD`, `PUT` и `DELETE` определены в HTTP как идемпотентные (RFC 9110), а «выставить статус paid» не нужен ключ. Ключи — для «создать», «списать», «увеличить».
- Для проектирования повторов и backoff вокруг ответов 429/503 смотрите `backend/rest-api-design` и `backend/rate-limiting`.

## Лучшие практики
- **Ключ выбирает клиент, один раз на логическую операцию.** Генерируйте UUIDv4, когда пользователь нажимает «Оплатить», сохраняйте его вместе с отложенным действием и отправляйте тот же ключ при каждом повторе до терминального ответа; затем отбрасывайте. Stripe советует UUID версии 4 или другую случайную строку с высокой энтропией, допускает до 255 символов и предупреждает не класть в ключ чувствительные данные (email, идентификаторы).
- **Считайте отпечаток запроса.** Хешируйте id аккаунта, метод, путь и каноническое тело (отсортированные ключи, стабильный формат чисел) через SHA-256 и храните отпечаток вместе с ключом. Если ключ пришёл с другим отпечатком, возвращайте `422 Unprocessable Content` (статус, который рекомендует черновик IETF Idempotency-Key) и ничего не выполняйте; Stripe тоже возвращает ошибку, когда параметры отличаются от исходного запроса.
- **Повторяйте сохранённый ответ дословно.** Сохраняйте код статуса и тело первого завершённого вызова и возвращайте именно их при следующих повторах с тем же ключом и отпечатком, включая тот же `charge_id`. Никогда не запускайте обработчик снова при повторе. Можно добавить заголовок-признак повтора, но клиенты не должны зависеть от него для корректности.
- **In-flight — это конфликт, а не второе выполнение.** Вставляйте ключ как `in_flight` атомарным create-if-absent (уникальный индекс в БД, Redis `SET NX PX`, условная запись DynamoDB) до вызова обработчика. Параллельный дубль получает `409 Conflict` (рекомендация черновика IETF, когда исходный запрос ещё обрабатывается); два воркера никогда не должны одновременно увидеть «ключа нет».
- **Явно выберите политику ошибок.** Stripe сохраняет код и тело ответа, как только выполнение эндпоинта началось, включая ошибки 500, и не сохраняет результат, если валидация не прошла или запрос конфликтует с параллельным. Пример здесь освобождает ключ, когда обработчик бросает исключение, чтобы повтор выполнился заново. Оба варианта допустимы, но освобождение безопасно, только когда побочный эффект и сохранённый результат фиксируются вместе — иначе падение после списания и до записи оставляет неоднозначный ключ, который либо спишет дважды, либо запрёт клиента. Используйте ту же транзакцию, outbox или фоновую зачистку зависших `in_flight`.
- **Истекайте ключи по задокументированному TTL.** Stripe удаляет ключи API v1 как минимум через 24 часа и считает повторно использованный после удаления ключ новым. Держите TTL не короче окна, в котором клиенты могут повторять запрос (24 часа как у Stripe), чистите истёкшие строки и сообщайте клиентам, что после истечения повтор выполнится заново.
- **Ограничивайте ключи арендатором и эндпоинтом.** Уникальность — в пределах аутентифицированного аккаунта (и обычно эндпоинта), поэтому включайте id аккаунта в ключ хранилища и никогда не возвращайте сохранённый ответ другому арендатору, угадавшему ту же строку. Идемпотентность не заменяет аутентификацию и ограничение частоты.
- **Для денег используйте надёжное общее хранилище.** Словарь в памяти процесса, как в примере, годится только для тестов и однопроцессных демо. Если хранилище может потерять ключи при нехватке памяти (вытеснение Redis, рестарт без персистентности), повтор выполнит операцию снова; для платежей предпочитайте БД, в которой уже лежит побочный эффект, или надёжное хранилище.
- **Наблюдайте за исходами.** Логируйте ключ, отпечаток, исход (`fresh`, `replay`, `conflict`), задержку и число вызовов обработчика. Рост конфликтов означает баг клиента или шторм повторов; рост `fresh` на повторах — что ключи не доходят до хранилища.
- **Проверяйте матрицу, включая конкурентность.** Один ключ и тело дважды → один вызов обработчика и идентичный повтор; тот же ключ, другое тело → 422 и без выполнения; два параллельных запроса → один fresh, другой 409; исключение обработчика → ключ освобождён и повтор fresh; после TTL → fresh; отсутствующий или слишком длинный ключ → 400; повтор байт-в-байт идентичен.

## Зависимости
Python 3.10+ и стандартная библиотека (`dataclasses`, `typing`) для примера. В продакшене: общее атомарное хранилище (уникальное ограничение PostgreSQL, Redis с персистентностью, DynamoDB) и каноническая сериализация JSON для отпечатков.

## Примеры

HTTP-поведение, которое моделирует хранилище; каждый запрос свёрнут в одну строку:

```text
POST /charges  Idempotency-Key: key-1  {"customer": 42, "amount": 100}  -> 201 {"charge_id": "ch_1"}  (fresh)
POST /charges  Idempotency-Key: key-1  {"customer": 42, "amount": 100}  -> 201 {"charge_id": "ch_1"}  (replay, handler not called)
POST /charges  Idempotency-Key: key-1  {"customer": 42, "amount": 200}  -> 422 key reused with a different request
POST /charges  Idempotency-Key: key-1  {"customer": 42, "amount": 100}  -> 409 request with this key is still in progress
POST /charges  Idempotency-Key: key-1  same body, 24 h + 1 s later      -> 201 {"charge_id": "ch_2"}  (fresh, key expired)
```

Хранилище `idempotency.py`: `run` возвращает `(status, body, outcome)`, где outcome — `fresh`, `replay` или `conflict`; отпечатки сравниваются до любого выполнения, а исключение освобождает ключ.

```python
from dataclasses import dataclass
from typing import Callable

TTL_SECONDS = 24 * 3600


@dataclass
class Entry:
    fingerprint: str
    status: str  # "in_flight" or "done"
    response: tuple[int, dict] | None = None
    created_at: float = 0.0


class IdempotencyStore:
    """Key -> response store for retry-safe writes; use an atomic shared store in production."""

    def __init__(self, ttl: float = TTL_SECONDS) -> None:
        self.ttl = ttl
        self._entries: dict[str, Entry] = {}

    def _live(self, key: str, now: float) -> Entry | None:
        entry = self._entries.get(key)
        if entry is not None and now - entry.created_at > self.ttl:
            del self._entries[key]
            return None
        return entry

    def run(self, key: str, fingerprint: str, now: float, handler: Callable[[], tuple[int, dict]]) -> tuple[int, dict, str]:
        """Return (status, body, outcome); outcome is fresh, replay or conflict."""
        entry = self._live(key, now)
        if entry is not None:
            if entry.fingerprint != fingerprint:
                return 422, {"error": "idempotency key reused with a different request"}, "conflict"
            if entry.status == "in_flight":
                return 409, {"error": "request with this idempotency key is still in progress"}, "conflict"
            assert entry.response is not None
            return entry.response[0], entry.response[1], "replay"
        self._entries[key] = Entry(fingerprint=fingerprint, status="in_flight", created_at=now)
        try:
            status, body = handler()
        except Exception:
            del self._entries[key]  # no outcome was stored: release the key so the retry can run
            raise
        self._entries[key].status = "done"
        self._entries[key].response = (status, body)
        return status, body, "fresh"


if __name__ == "__main__":
    store = IdempotencyStore()
    calls = 0

    def charge() -> tuple[int, dict]:
        global calls
        calls += 1
        return 201, {"charge_id": f"ch_{calls}"}

    def duplicate() -> tuple[int, dict]:
        raise AssertionError("a replay must not run the handler again")

    print(store.run("key-1", "charge:42:100", 0.0, charge))
    print(store.run("key-1", "charge:42:100", 5.0, charge))
    print(store.run("key-1", "charge:42:200", 6.0, charge))
    print("handler calls:", calls)

    def slow_refund() -> tuple[int, dict]:
        print("while in flight:", store.run("key-2", "refund:7", 1.0, duplicate)[:2])
        return 200, {"refund": "rf_1"}

    print("slow:", store.run("key-2", "refund:7", 1.0, slow_refund))
    print("after ttl:", store.run("key-1", "charge:42:100", 86401.0, charge))
    print("handler calls:", calls)
```

Что печатает `python idempotency.py` — одно свежее списание, повтор с тем же `charge_id`, конфликт 422, 409 во время выполнения и свежее списание после 24-часового TTL:

```text
(201, {'charge_id': 'ch_1'}, 'fresh')
(201, {'charge_id': 'ch_1'}, 'replay')
(422, {'error': 'idempotency key reused with a different request'}, 'conflict')
handler calls: 1
while in flight: (409, {'error': 'request with this idempotency key is still in progress'})
slow: (200, {'refund': 'rf_1'}, 'fresh')
after ttl: (201, {'charge_id': 'ch_2'}, 'fresh')
handler calls: 2
```

Таблица состояний, стоящая за `run`:

```text
existing state         same fingerprint                       different fingerprint
none                   create in_flight, run handler (fresh)  create in_flight, run handler (fresh)
in_flight              409 Conflict                           422 Unprocessable Content
done                   replay stored status + body            422 Unprocessable Content
older than TTL (24 h)  deleted, treated as none (fresh)        deleted, treated as none (fresh)
handler raises         entry deleted, exception propagates     entry deleted, exception propagates
```

## По шагам
1. Перечислите неидемпотентные эндпоинты записи и задокументируйте, что они требуют `Idempotency-Key` (с `400` при отсутствии, как предлагает черновик IETF), формат ключа и хранение 24 часа.
2. На клиенте создавайте ключ в начале логического действия, сохраняйте его с отложенным действием, используйте при каждом повторе и создавайте новый ключ только для нового действия.
3. На сервере проверьте ключ (наличие, длину ≤ 255, печатные символы), аутентифицируйте вызывающего и посчитайте отпечаток из id аккаунта, метода, пути и канонического тела.
4. Атомарно вставьте ключ как `in_flight` в общее хранилище; если запись уже есть, верните повтор, 409 или 422 по таблице состояний.
5. Выполните обработчик так, чтобы побочный эффект и сохранённый результат фиксировались вместе (та же транзакция БД или запись outbox, которую завершает релей), затем пометьте запись `done` со статусом и телом.
6. Верните свежий ответ; при следующих повторах возвращайте сохранённый ответ без изменений. При исключении примените выбранную политику ошибок и позаботьтесь, чтобы зависшие `in_flight` восстанавливались, а не висели вечно.
7. Удаляйте истёкшие ключи, следите за частотой `fresh`/`replay`/`conflict` и до запуска прогоните матрицу тестов, включая двух параллельных воркеров против настоящего хранилища.

## Валидация
- `python idempotency.py` завершается с кодом 0 и печатает восемь задокументированных строк: `fresh`, `replay` с тем же `charge_id`, конфликт 422, `handler calls: 1`, 409 во время выполнения, `slow: (200, {'refund': 'rf_1'}, 'fresh')`, свежий `ch_2` после TTL и `handler calls: 2`.
- `IdempotencyStore.run` возвращает `fresh` один раз, `replay` при повторах с тем же отпечатком, конфликт 422 при другом отпечатке и 409, пока запись `in_flight`; при повторе и конфликте обработчик не вызывается.
- Когда обработчик бросает исключение, оно пробрасывается, а ключ освобождается, поэтому следующий вызов выполняется заново; после 24-часового TTL (`now - created_at > 86400`) тот же ключ выполняется заново.
- Демо однопроцессное и в памяти: оно доказывает автомат состояний, а не атомарность между воркерами и персистентность. Проверяйте их на настоящем хранилище (уникальное ограничение или `SET NX`) конкурентным тестом; демо хранит статус и тело, но не заголовки.

## Решение проблем
- Двойные списания при конкурентности: два запроса прочитали ключ до того, как кто-то его вставил; вставляйте `in_flight` атомарным create-if-absent до вызова обработчика и трактуйте проигравшего как 409 (или дождитесь сохранённого результата).
- Повтор после таймаута списывает дважды: первая попытка упала после побочного эффекта, но до сохранения результата, и ключ освободился; фиксируйте эффект и результат атомарно и добавьте зачистку зависших `in_flight`.
- Ключ с другим телом возвращает старый результат: отпечаток не сравнивается; хешируйте каноническое тело, храните его с ключом и возвращайте 422 при несовпадении.
- Законные повторы получают 422: клиент перегенерировал ключ при повторе или сериализация тела изменилась между попытками (порядок ключей, пробелы, формат чисел); сохраняйте ключ и канонизируйте тело до хеширования.
- Повторы перестали работать после деплоя или масштабирования: хранилище — память процесса или кэш с вытеснением; переходите на надёжное общее хранилище.
- Клиент повторил запрос через сутки и его списали снова: TTL истёк; держите TTL дольше окна повторов клиента, документируйте истечение и требуйте от клиентов повторять в его пределах.
- Арендатор может повторить ключ другого арендатора: поиск не ограничен аккаунтом; включайте id аккаунта в ключ хранилища и никогда не возвращайте ответ, сохранённый для другого арендатора.
- Каждый повтор возвращает первую ошибку даже после исправления payload: ошибка закэширована под ключом; клиенты должны брать новый ключ после терминального 4xx, либо политика должна хранить только те исходы, которые вы готовы повторять.

## Первоисточники
- [IETF draft: The Idempotency-Key HTTP Header Field](https://datatracker.ietf.org/doc/html/draft-ietf-httpapi-idempotency-key-header) · [RFC 9110: HTTP Semantics (idempotent methods)](https://www.rfc-editor.org/rfc/rfc9110.html)
- [Stripe: Idempotent requests](https://docs.stripe.com/api/idempotent_requests) · [Stripe blog: Designing robust API retries with idempotency keys](https://stripe.com/blog/idempotency)
- [AWS Builders' Library: Making retries safe with idempotent APIs](https://aws.amazon.com/builders-library/making-retries-safe-with-idempotent-APIs/) · [Brandur: Idempotency keys](https://brandur.org/idempotency-keys) · [MDN: Idempotent](https://developer.mozilla.org/en-US/docs/Glossary/Idempotent)
