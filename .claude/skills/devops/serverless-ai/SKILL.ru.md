---
name: serverless-ai
description: "Serverless AI inference (Cloudflare Workers, Lambda)"
category: devops
tags: [serverless-ai, devops, russian]
models: [sonnet, opus]
version: "1.0"
language: ru
original: serverless-ai
---
# Serverless AI

> Поставьте перед инференсом ограниченный и аутентифицированный контракт приложения.

## Быстрый старт

Сохраните полный блок Python ниже как `demo.py` и запустите. Пример использует только синтетические данные.

```bash
python3 -I -S demo.py
```

## Когда использовать

- Подходит для нерегулярных запросов и отдельных фоновых задач; измеряйте холодный старт и задержку очереди.
- Для инференса дольше клиентского соединения нужен долговечный путь выполнения задачи.

## Практики

- Проверяйте личность и квоту арендатора до начала работы. Ограничивайте байты до JSON и отдельно лимиты токенов конкретной модели.
- Различайте throttling/таймаут и неверный ввод; ограничивайте повторения всех компонентов. Для повторов задач нужна идемпотентность.
- Сверяйте модель, регион и интеграцию по документации провайдера; не обещайте универсальные модель, runtime и задержку.

## Зависимости

Python 3.11+ и стандартная библиотека; пакеты, ключи и сеть не нужны.

## Примеры

```python
import json
from collections.abc import Callable

def run_demo(body: bytes, infer: Callable[[str, int], str]) -> tuple[int, str]:
    if len(body) > 256:
        return 413, "body too large"
    try:
        payload = json.loads(body.decode("utf-8"))
    except ValueError:
        return 400, "invalid JSON"
    if not isinstance(payload, dict) or set(payload) != {"prompt", "max_output"}:
        return 400, "invalid request"
    prompt, cap = payload["prompt"], payload["max_output"]
    if not isinstance(prompt, str) or not prompt.strip() or type(cap) is not int or not 1 <= cap <= 80:
        return 400, "invalid request"
    return 200, infer(prompt, cap)

calls: list[tuple[str, int]] = []

def sample(prompt: str, cap: int) -> str:
    calls.append((prompt, cap))
    return "synthetic result"

assert run_demo(b"x" * 257, sample)[0] == 413
assert run_demo(b'{"prompt":"demo","max_output":true}', sample)[0] == 400
assert run_demo(b"bad json", sample)[0] == 400
assert not calls
assert run_demo(b'{"prompt":"demo","max_output":20}', sample) == (200, "synthetic result")
assert calls == [("demo", 20)]
print("bounded inference ingress: PASS")
```

## Пошагово

1. Задайте ограничение на шлюзе и проверьте контракт на входе приложения.
2. Оборачивайте провайдерский вызов узким адаптером с явными таймаутами и измеренным использованием.
3. Для фоновых задач возвращайте ID; отдельно проверяйте доступ к статусу и результату.
4. Проверьте таймауты, throttling, повтор, отмену и удаление данных в отдельной тестовой среде.

## Проверка

- Пример проверяет лимит байтов, форму запроса, отказ на bool и число вызовов заглушки. Байты не измеряют токены.

## Диагностика

- При росте расходов без роста трафика разделите в данных повторы очереди, повторы провайдера и ответы из кэша.

## Источники

- [AWS: Invoke Bedrock models with Step Functions](https://docs.aws.amazon.com/step-functions/latest/dg/connect-bedrock.html)
- [AWS: Lambda best practices](https://docs.aws.amazon.com/lambda/latest/dg/best-practices.html)
