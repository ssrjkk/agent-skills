# Go REST API and WebSockets: reproducible skill checks

December 13, 2026 UTC. Both English and Russian examples were checked.
The former Go quick start ran a module with no entry point, and its
partial examples referenced missing handlers or used unrelated routers.
The former WebSocket quick start referred to an absent script; snippets
did not form one connection lifecycle and the reconnect delay did not
survive reconnects. The new exercises are intentionally small, complete,
and testable from a clean directory.

| Skill | What actually ran | Limit |
| --- | --- | --- |
| Go REST API | Go 1.27.4 compiled the code copied from each language and ran eleven cases using `httptest`. Two quote boundaries returned the expected integer cents. Missing or invalid data, unknown fields, an extra JSON value, too-large body, wrong media type, method and path produced their documented statuses. | This tests the handler and router, not deployment latency, network behavior or durable writes. The standard decoder still accepts duplicate JSON object keys; no stricter contract is claimed. |
| WebSockets | Node 24.24.0 and ws 8.23.2 opened real local connections from each language. Valid messages echoed, an unsupported operation closed with 1008, a new connection succeeded, and normal close produced 1000. Test cleanup closed peers and server. | Loopback only; it does not test TLS, browser authentication, heartbeat, throughput, or behavior behind a proxy. Payload and pending-byte limits are configured, but load was not benchmarked. |

Reproduction: set `GO_SKILL_BINARY` to a compatible Go executable and
`WS_SKILL_NODE_MODULES` to the directory containing an isolated
`ws@8` install, then run
`python -m pytest -q tests/test_go_ws_skill_examples.py`. The test
extracts the published code from the skill files and does not invent an
extra application around the snippets.

References: [Go method routing](https://go.dev/blog/routing-enhancements),
[Go httptest](https://pkg.go.dev/net/http/httptest),
[ws documentation](https://github.com/websockets/ws), and
[the browser WebSocket API](https://developer.mozilla.org/en-US/docs/Web/API/WebSocket).
