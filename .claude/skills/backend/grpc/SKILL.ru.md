---
name: grpc
description: "Build and verify typed gRPC services with Python and protobuf, including unary calls, server streaming, and status errors."
category: backend
tags: [grpc, backend, russian]
models: [sonnet, opus]
version: 1.1
language: ru
original: grpc
author: ssrjkk
---
# gRPC

> Опишите типизированный RPC-контракт и проверьте его по локальному соединению.

## Быстрый старт
Возьмите чистый каталог и Python 3.12. Установите рантайм и генератор
одной версии в изолированное окружение. На Windows подойдёт WSL или
прямой запуск Python из виртуального окружения.

```bash
python -m venv .venv
. .venv/bin/activate
python -m pip install "grpcio==1.86.0" "grpcio-tools==1.86.0"
```

## Когда использовать
- Типизированные вызовы между управляемыми сервисами или разными языками.
- Запрос и ответ, ограниченный поток или установленный потоковый контракт.
- Когда клиенты поддерживают HTTP/2 и версионированные привязки.
- Предпочтите простой HTTP API, если браузер, кеш или инфраструктура
  плохо совместимы с отдельным gRPC-транспортом.

## Лучшие практики

### Совместимость контрактов
- Не меняйте номера полей; резервируйте номера и имена удалённых полей.
  Проверяйте изменения типов по правилам совместимости protobuf.
- Несовместимый контракт вынесите в новую версию пакета или сервиса.
  Учитывайте поведение старых клиентов при неизвестных полях.
- В контракте опишите статусы ошибок и завершение потока, не только успех.

### Жизненный цикл и эксплуатация
- Задавайте дедлайн на клиенте и передавайте остаток бюджета дальше.
- Долгая работа сервера должна учитывать отмену: дедлайн клиента
  сам по себе не останавливает прикладную работу.
- Повторяйте только явно безопасные операции и ограничивайте повторы.
  Ошибка транспорта не доказывает, что операция не выполнялась.
- В реальной системе используйте TLS и отдельно проверяйте аутентификацию
  и права. Открытый учебный слушатель не предназначен для публикации.

## Зависимости
Пример использует Python, grpcio, protobuf (устанавливается пакетом
инструментов) и grpcio-tools той же версии. Отдельный protoc и второй
язык программирования не требуются.

```bash
python -m grpc_tools.protoc --version
```

## Примеры
Сохраните схему как `greeting.proto`:

```proto
syntax = "proto3";
package greeting.v1;

service Greeter {
  rpc Greet (GreetingRequest) returns (GreetingReply);
  rpc Stream (GreetingRequest) returns (stream GreetingReply);
}
message GreetingRequest {
  string name = 1;
}
message GreetingReply {
  string text = 1;
}
```

Сгенерируйте привязки в том же каталоге:

```bash
python -m grpc_tools.protoc -I. --python_out=. --grpc_python_out=. greeting.proto
```

Сохраните блок как `demo.py`. Он запускает настоящий сервер на временном
локальном порту, проверяет оба вызова, закрывает канал и останавливает сервер.

```python
from concurrent.futures import ThreadPoolExecutor

import grpc
import greeting_pb2 as pb
import greeting_pb2_grpc as rpc


class Greeter(rpc.GreeterServicer):
    def Greet(self, request, context):
        name = request.name.strip()
        if not name:
            context.abort(grpc.StatusCode.INVALID_ARGUMENT, "name required")
        return pb.GreetingReply(text=f"Hello {name}")

    def Stream(self, request, context):
        reply = self.Greet(request, context)
        for i in range(2):
            if not context.is_active():
                return
            yield pb.GreetingReply(text=f"{reply.text} #{i}")


def expect_status(expected, call):
    try:
        call()
    except grpc.RpcError as error:
        assert error.code() == expected, error.code()
    else:
        raise AssertionError(f"expected {expected}")


def main():
    with ThreadPoolExecutor(max_workers=2) as pool:
        server = grpc.server(pool)
        rpc.add_GreeterServicer_to_server(Greeter(), server)
        port = server.add_insecure_port("127.0.0.1:0")
        server.start()
        try:
            with grpc.insecure_channel(f"127.0.0.1:{port}") as channel:
                grpc.channel_ready_future(channel).result(timeout=5)
                stub = rpc.GreeterStub(channel)
                request = pb.GreetingRequest(name="Ada")
                assert stub.Greet(request, timeout=2).text == "Hello Ada"
                assert [r.text for r in stub.Stream(request, timeout=2)] == [
                    "Hello Ada #0", "Hello Ada #1",
                ]
                expect_status(
                    grpc.StatusCode.INVALID_ARGUMENT,
                    lambda: stub.Greet(pb.GreetingRequest(), timeout=2),
                )
        finally:
            server.stop(grace=0).wait(timeout=5)
    print("unary, stream, invalid_argument: OK")


if __name__ == "__main__":
    main()
```

```bash
python demo.py
```

## Пошаговый процесс
1. Определите сообщения, тип вызова и семантику ошибок до генерации.
2. Сгенерируйте привязки версионированным компилятором.
3. Реализуйте и зарегистрируйте сервис на сервере.
4. Проверьте unary-ответ, полный поток и отклонённый запрос.
5. До деплоя проверьте доступ, отмену и наблюдаемость.

## Валидация
- Пример выводит `unary, stream, invalid_argument: OK`.
- Unary возвращает одно значение, stream возвращает два по порядку.
- Пустое имя возвращает `INVALID_ARGUMENT` через RPC-транспорт.
- Это проверка настоящего локального протокола, не TLS, переподключения,
  истечения дедлайна, совместимости разных языков или нагрузки.

## Решение проблем
- Ошибка импорта: пересоздайте оба файла привязок из каталога проекта.
- Истёк дедлайн: проверьте сквозной бюджет, прежде чем его увеличивать.
- Unimplemented: проверьте имя сервиса и регистрацию на сервере.
- Источники: [Python basics](https://grpc.io/docs/languages/python/basics/),
  [дедлайны](https://grpc.io/docs/guides/deadlines/),
  [рекомендации protobuf](https://protobuf.dev/best-practices/dos-donts/).
