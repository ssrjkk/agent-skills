---
name: redis
description: "Design Redis caches with atomic expiry, invalidation, and a verified local lab. Use for cache hits, TTLs, and eviction decisions."
category: database
tags: [redis, cache, sessions, queues, pubsub, rate-limiting, in-memory]
models: [sonnet, opus, gpt-6, gemini-3, glm-5]
version: "1.1.0"
created: 2026-09-20
updated: 2026-12-13
author: ssrjkk
---
# Redis

> Use Redis for a cache with explicit expiry and invalidation; do not confuse cache behavior with durable system-of-record guarantees.

## Quick Start
```bash
redis-server --version
redis-cli --version
```

## When to Use
- Hot read caching, counters, temporary state and ranked records.
- For durable work delivery, consider Streams or a dedicated broker rather than Pub/Sub, which is at-most-once and does not buffer messages for disconnected subscribers.

## Best Practices
- Use namespaced keys and set the value and TTL in one command. SET key value NX EX seconds only writes if the key is absent.
- An empty string is a valid hit. Distinguish it from a missing key. On a write to the source of truth, design explicit invalidation or accept a documented freshness window.
- Choose an eviction policy and capacity from workload measurements. Eviction is separate from expiry; no policy guarantees that writes cannot fail.
- Use short timeouts and decide how clients handle an unavailable cache. Add ACLs and TLS for real deployments; protected mode is not a substitute for access control.
- Locks need an ownership token, a defined lease and safe release; this cache example is not a distributed-lock recipe.

## Dependencies
The sample needs Python 3.10+, Redis server and redis-cli 8.x, and a Unix-like host. The disposable server listens only on 127.0.0.1 on a temporary port, keeps protected mode enabled, and uses a random password in a mode-0600 configuration file. It intentionally omits persistence only for this exercise.

```bash
command -v redis-server redis-cli
```

## Examples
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

## Step-by-Step
1. Check runtime versions.
2. Save the complete example as demo.py in an empty work directory.
3. Run it and read the expected results below.
4. Separate disposable lab assumptions from actual deployment requirements.

## Validation
Expect an unauthenticated rejection, authenticated PONG, a missing GET, an empty hit, a rejected conditional write, positive TTL, and TTL -2 after DEL. The fixture verifies that expiry is recorded, not the timing of Redis eviction.

## Troubleshooting
- TTL -1 means no expiry; -2 means the key does not exist.
- If the temporary port was taken, rerun the demo in a clean local environment. Do not expose a port or switch off protected mode to make the demo pass.
- If stale data appears, inspect source writes, invalidation timing and TTL before increasing capacity.
- [SET](https://redis.io/docs/latest/commands/set/), [TTL](https://redis.io/docs/latest/commands/ttl/), [Pub/Sub](https://redis.io/docs/latest/develop/pubsub/), [eviction](https://redis.io/docs/latest/develop/reference/eviction/).
