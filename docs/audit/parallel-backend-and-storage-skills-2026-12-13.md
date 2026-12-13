# Parallel skill audit: backend and storage

December 13, 2026 UTC. Both published languages were reviewed and the
literal learner-facing examples were extracted to clean working
directories. The tests do not contact third-party application servers.
The framework packages and toolchains were installed in isolated
environments; the examples use synthetic inputs.

| Skill | Observed proof | Not established |
| --- | --- | --- |
| Deno Runtime | Deno 2.9.9 served the status route over loopback using narrow network permission. The app returned 200 JSON, 405 with Allow and 404. Replaced broad permissions and incomplete dependency examples. | Bundling or a production deployment. |
| GraphQL | GraphQL.js 16.15.0 executed real schema validation and queries: selected fields, missing-entity null, invalid required variable, and unknown field. Replaced undefined fragments. | Network transport, batching, or query cost under load. |
| NestJS | Nest 11.2.12 and TypeScript 5.9.3 ran dependency injection and input validation: successful 201 and expected 400 conditions. | Database/authentication or an upgrade to Nest 12. |
| gRPC | grpcio/grpcio-tools 1.86.0 generated stubs and performed a real loopback unary request, ordered stream and INVALID_ARGUMENT. | TLS, deadline expiration or a production deployment. |
| Rust Tokio | Rust 1.100.1/Tokio 1.54.2 ran a bounded queue, drain/join, virtual-time timeout and explicit cancellation. | Throughput or network deployment. |
| SQLite | SQLite 3.53.1 exercised foreign-key rollback, parallel reader snapshot in WAL, a rejected second writer and backup integrity. | Crash durability and production capacity. |
| Redis | Redis 8.6.10 from official source required authentication on loopback. Tested SET NX EX, miss versus empty hit, TTL and delete. | Real-time expiry timing, failover and deployment capacity. |
| .NET | .NET SDK 10.0.405 created a fresh minimal API and returned four real loopback results: health, known stock, invalid SKU, and not found. | Database, access control, and production hosting. |
| Laravel | Laravel 13.46.0 with PHP 8.4.28 and Composer 2.11.4 created a fresh app and answered the same four HTTP assertions. | SQL data, authentication, or cloud deployment. |
| Spring Boot | Spring Boot 4.2.0, OpenJDK 21.0.13.1 and Maven 3.9.12 built the sample and answered all four loopback HTTP assertions. | Production routing, databases, or load. |

Primary sources are linked in each skill and include the [Deno permissions manual](https://docs.deno.com/runtime/fundamentals/security/),
[Nest validation docs](https://docs.nestjs.com/techniques/validation),
[GraphQL validation](https://graphql.org/learn/validation/),
[gRPC Python basics](https://grpc.io/docs/languages/python/basics/),
[Tokio channels](https://tokio.rs/tokio/tutorial/channels),
[SQLite WAL](https://sqlite.org/wal.html), [Redis SET](https://redis.io/docs/latest/commands/set/), [ASP.NET Core Minimal APIs](https://learn.microsoft.com/aspnet/core/fundamentals/minimal-apis), [Laravel routing](https://laravel.com/docs/13.x/routing), and [Spring REST Service](https://spring.io/guides/gs/rest-service).

Replays: `tests/test_js_backend_skill_examples.py`,
`tests/test_rpc_tokio_skill_examples.py`,
`tests/test_sqlite_redis_skill_examples.py`, and `tests/test_backend_platform_skill_examples.py`. Each file documents its
opt-in runtime variables. Plain CI can skip these external runtimes; it
still validates structure, site generation and the full Python type check.
