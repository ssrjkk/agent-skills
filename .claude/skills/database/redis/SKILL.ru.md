---
name: redis
description: "Проектировать кеш Redis с атомарной установкой TTL, инвалидацией и проверяемым примером на локальном сервере."
category: database
tags: [redis, database, russian]
models: [sonnet, opus]
version: "1.1.0"
language: ru
original: redis
author: ssrjkk
updated: 2026-12-13
---
# Redis

> Кеш с явным сроком жизни и инвалидацией, а не обещание долговечности источника истины.

## Быстрый старт
```bash
redis-server --version
redis-cli --version
```

## Когда использовать
- Кеш частых чтений, счётчики, временное и ранжированное состояние.
- Для надёжной доставки задач рассмотрите Streams или отдельный брокер. Pub/Sub доставляет не более одного раза и не хранит сообщения для отключённых подписчиков.

## Лучшие практики
- Добавляйте пространство имён к ключам и задавайте значение и TTL одной командой. SET key value NX EX seconds пишет только при отсутствии ключа.
- Пустая строка является попаданием в кеш. Отличайте её от отсутствующего ключа. При записи в источник истины определите инвалидацию или допустимый интервал устаревания.
- Выбирайте ёмкость и политику вытеснения по измеренной нагрузке. Вытеснение и истечение TTL различны; политика не гарантирует успех записи.
- Ограничьте тайм-ауты и продумайте поведение при недоступном кеше. В реальном развёртывании используйте ACL и TLS; protected mode не заменяет контроль доступа.
- Блокировки требуют токена владельца, срока аренды и безопасного освобождения. Этот пример не реализует распределённую блокировку.

## Зависимости
Нужны Python 3.10+, Redis server и redis-cli 8.x и Unix-подобная система. Одноразовый сервер слушает только 127.0.0.1 на временном порту. Protected mode включён, случайный пароль хранится во временном файле с правами 0600. Сохранение данных отключено только в упражнении.

```bash
command -v redis-server redis-cli
```

## Примеры
```python
import json
import os
import secrets
import socket
import subprocess
import time
from pathlib import Path
from tempfile import TemporaryDirectory

server = os.environ.get("REDIS_SERVER", "redis-server")
cli = os.environ.get("REDIS_CLI", "redis-cli")
with TemporaryDirectory(prefix="redis-cache-") as directory:
    with socket.socket() as probe:
        probe.bind(("127.0.0.1", 0))
        port = probe.getsockname()[1]

    password = secrets.token_hex(24)
    config = Path(directory) / "redis.conf"
    fd = os.open(config, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    with os.fdopen(fd, "w", encoding="utf-8") as out:
        out.write(f"bind 127.0.0.1\nport {port}\nprotected-mode yes\n")
        out.write(f'requirepass {password}\nsave ""\nappendonly no\n')

    target = [cli, "-h", "127.0.0.1", "-p", str(port)]
    env = {**os.environ, "REDISCLI_AUTH": password}
    with (Path(directory) / "redis.log").open("w+") as log:
        process = subprocess.Popen([server, str(config)], cwd=directory,
                                   stdout=log, stderr=subprocess.STDOUT)
        try:
            def command(*words):
                return json.loads(subprocess.check_output(
                    [*target, "--json", *words], env=env,
                    stderr=subprocess.DEVNULL, timeout=2, text=True
                ))

            for _ in range(100):
                if process.poll() is not None:
                    log.seek(0)
                    raise RuntimeError(log.read())
                try:
                    if command("PING") == "PONG":
                        break
                except (subprocess.CalledProcessError, json.JSONDecodeError):
                    pass
                time.sleep(0.05)
            else:
                raise RuntimeError("Disposable Redis did not become ready")

            no_auth = {k: v for k, v in os.environ.items() if k != "REDISCLI_AUTH"}
            rejected = subprocess.run([*target, "PING"], env=no_auth,
                                      capture_output=True, text=True, timeout=2)
            assert "NOAUTH" in rejected.stdout + rejected.stderr
            key = "demo:cache:profile:1"
            assert command("GET", key) is None
            assert command("SET", key, "", "NX", "EX", "60") == "OK"
            assert command("GET", key) == ""
            assert command("SET", key, "not written", "NX", "EX", "20") is None
            assert command("GET", key) == ""
            assert 0 < command("TTL", key) <= 60
            assert command("DEL", key) == 1
            assert command("TTL", key) == -2
        finally:
            process.terminate()
            try:
                process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                process.kill()
                process.wait(timeout=5)
print("Redis auth, miss, empty hit, TTL and invalidation verified")
```

```bash
python demo.py
```

## Пошаговый процесс
1. Проверьте версии среды.
2. Сохраните полный пример в demo.py в пустом рабочем каталоге.
3. Запустите его и сопоставьте с ожидаемыми результатами.
4. Отделите допущения лаборатории от требований развёртывания.

## Валидация
Ожидаются отказ без пароля, PONG после аутентификации, промах GET, попадание с пустой строкой, отказ повторной условной записи, положительный TTL и TTL -2 после DEL. Пример проверяет настройку TTL, а не точность времени вытеснения.

## Решение проблем
- TTL -1 означает отсутствие срока жизни, -2 означает отсутствие ключа.
- Если временный порт занят, заново запустите пример в изолированном окружении. Не открывайте порт и не отключайте protected mode ради примера.
- Для устаревших данных сначала изучите запись в источник, инвалидацию и TTL.
- [SET](https://redis.io/docs/latest/commands/set/), [TTL](https://redis.io/docs/latest/commands/ttl/), [Pub/Sub](https://redis.io/docs/latest/develop/pubsub/), [eviction](https://redis.io/docs/latest/develop/reference/eviction/).
