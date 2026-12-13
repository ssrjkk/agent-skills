---
name: websockets
description: 'Build bounded WebSocket message handling with ws and verify echo, rejection, reconnect, and cleanup through a local real connection.'
category: backend
tags: [websockets, backend, russian]
models: [sonnet, opus]
version: 1.1
language: ru
original: websockets
author: ssrjkk
---
# WebSockets

> Проверьте полный цикл локального WebSocket-соединения на ограниченном echo-протоколе.

## Быстрый старт
Возьмите Node.js 22+ или более новую поддерживаемую LTS и новый рабочий каталог. Лаборатория слушает только loopback на временном порту.

```bash
npm init -y
npm install ws@8
```

## Когда использовать
- Двусторонние обновления, для которых не хватает опроса или одностороннего SSE.
- Проверка протокола, отказа по сообщению и нового подключения.
- Изучение локального цикла до комнат и брокеров.

## Лучшие практики

### Явная граница
- Разбирайте сообщения с обработкой ошибок. Проверяйте тип и ограниченный размер до чтения полей.
- Ограничивайте объём сообщения и накопленные байты; задайте правило закрытия или сброса.
- Для браузера проверяйте ожидаемый Origin, а аутентификацию выполняйте отдельно. Origin не заменяет её.

### Проверяемые эксплуатационные требования
- Для реальной службы нужны TLS, проверка прав на сообщения и heartbeat.
- После неожиданного закрытия добавьте нарастающую задержку и разброс. Штатное закрытие не должно запускать бесконечный reconnect.
- До заявлений о мощности проверьте backpressure и повторы при реальной нагрузке.

## Зависимости
В примере ws 8 и node:test. Он намеренно локальный и проходит реальное рукопожатие WebSocket без браузера, прокси и аккаунта.

```bash
node --version
npm ls ws
```

## Примеры
Сохраните приложение как `socket-lab.mjs`, тесты как `socket-lab.test.mjs` в одном новом каталоге.

```javascript
import { WebSocket, WebSocketServer } from "ws";

export function startLab() {
  const server = new WebSocketServer({
    host: "127.0.0.1", port: 0, maxPayload: 1024, perMessageDeflate: false,
  });
  server.on("connection", peer => {
    peer.on("error", () => peer.terminate());
    peer.on("message", (bytes, isBinary) => {
      if (isBinary) return peer.close(1003, "text required");
      let message;
      try {
        message = JSON.parse(bytes.toString("utf8"));
      } catch {
        return peer.close(1007, "invalid JSON");
      }
      if (message?.type !== "echo" || typeof message.text !== "string" ||
          message.text.length === 0 || message.text.length > 80) {
        return peer.close(1008, "invalid message");
      }
      if (peer.readyState !== WebSocket.OPEN) return;
      if (peer.bufferedAmount > 4096) return peer.close(1013, "try again");
      peer.send(JSON.stringify({ type: "echo", text: message.text }));
    });
  });
  return server;
}
```

```javascript
import assert from "node:assert/strict";
import { once } from "node:events";
import { test } from "node:test";
import { WebSocket } from "ws";
import { startLab } from "./socket-lab.mjs";

test("echo, reject, reconnect and close", { timeout: 5000 }, async () => {
  const server = startLab();
  const peers = [];
  try {
    await once(server, "listening");
    const address = server.address();
    const url = `ws://127.0.0.1:${address.port}`;
    async function connect() {
      const socket = new WebSocket(url);
      peers.push(socket);
      await once(socket, "open");
      return socket;
    }
    async function echo(socket, text) {
      const reply = once(socket, "message");
      socket.send(JSON.stringify({ type: "echo", text }));
      const [bytes] = await reply;
      assert.deepEqual(JSON.parse(bytes.toString()), { type: "echo", text });
    }
    const first = await connect();
    await echo(first, "hello");
    const rejected = once(first, "close");
    first.send(JSON.stringify({ type: "unknown", text: "hello" }));
    assert.equal((await rejected)[0], 1008);

    const second = await connect();
    await echo(second, "again");
    const finished = once(second, "close");
    second.close(1000);
    assert.equal((await finished)[0], 1000);
  } finally {
    for (const peer of peers) peer.terminate();
    for (const peer of server.clients) peer.terminate();
    await new Promise((resolve, reject) => server.close(
      error => error ? reject(error) : resolve(),
    ));
  }
});
```

```bash
node --test socket-lab.test.mjs
```

Корректное сообщение возвращается клиенту, неизвестный тип закрывается кодом 1008. Новое соединение работает и закрывается кодом 1000.

## Пошаговый процесс
1. Запишите формат входа или сообщения и ожидаемые результаты.
2. Реализуйте минимальную маршрутизацию или цикл соединения, который можно проверить.
3. Проверьте успех, отказ и завершение через настоящий тест.
4. Добавляйте хранение, доступ и деплой только после определения их границ.
5. Отдельно проверьте реальные условия, прежде чем заявлять пропускную способность, доступность или безопасность.

## Валидация
- Проверьте echo, ожидаемое закрытие по правилам и успешное новое соединение.
- После теста клиентские соединения и сервер закрываются.
- Фикстура не проверяет нагрузку, удалённые сбои и браузерную аутентификацию.

## Решение проблем
- Процесс жив после теста: закройте клиентов до ожидания сервера.
- [Документация ws](https://github.com/websockets/ws), [WebSocket в браузере](https://developer.mozilla.org/en-US/docs/Web/API/WebSocket).
