---
name: websockets
description: 'Build bounded WebSocket message handling with ws and verify echo, rejection, reconnect, and cleanup through a local real connection.'
category: backend
tags: [websockets, realtime, socket.io, chat, live-updates, bidirectional]
models: [sonnet, opus, gpt-6, gemini-3, glm-5]
version: 1.1.0
created: 2026-09-29
updated: 2026-12-13
author: ssrjkk
---
# WebSockets

> Verify a complete local WebSocket connection lifecycle with a bounded echo protocol.

## Quick Start
Use Node.js 22+ or a supported newer LTS and a new working directory. The lab only binds to loopback on an ephemeral port and does not accept deployment traffic.

```bash
npm init -y
npm install ws@8
```

## When to Use
- Bidirectional updates that are not adequately served by periodic fetch or one-way SSE.
- Testing an explicit message protocol, connection rejection and reconnect behavior.
- Learning local lifecycle behavior before adding shared rooms or a broker.

## Best Practices

### Define the boundary
- Parse messages inside error handling. Validate a type and bounded payload before using fields.
- Limit total payload and pending bytes; set a clear close or drop policy.
- For browser traffic, check the intended Origin and authenticate separately. Origin is not authentication.

### Keep operational claims honest
- For a real service use TLS, per-message authorization and an explicit heartbeat.
- Back off and add jitter after abnormal closure. An intentional close should not trigger an endless retry loop.
- Test backpressure and reconnect under actual load before declaring capacity.

## Dependencies
The demo uses ws 8 and node:test. It is intentionally local and exercises the real WebSocket handshake without a browser, proxy or account.

```bash
node --version
npm ls ws
```

## Examples
Save the application as `socket-lab.mjs` and the tests as `socket-lab.test.mjs` in the same new directory.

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

A valid message is echoed; an unsupported message closes with 1008. A fresh connection still works and closes normally with 1000.

## Step-by-Step
1. Write the supported input or message format and expected outcomes.
2. Implement the smallest routing or connection lifecycle that can be checked.
3. Exercise acceptance, rejection and cleanup from the actual test harness.
4. Add persistence, authentication or deployment behavior only when their boundaries are clear.
5. Verify the real system separately before reporting throughput, uptime or security.

## Validation
- Verify the echo, expected policy close and a successful new connection.
- The harness closes peers and the server after the test.
- This fixture does not establish resilience to load, remote failures or browser authentication correctness.

## Troubleshooting
- A live process after tests: close clients before waiting on the server.
- [ws documentation](https://github.com/websockets/ws) and [browser WebSocket API](https://developer.mozilla.org/en-US/docs/Web/API/WebSocket).
