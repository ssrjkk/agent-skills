---
name: nginx
description: "Configure and verify an Nginx HTTP reverse proxy, including upstream health, timeouts and trusted headers."
category: devops
tags: [nginx, reverse-proxy, load-balancing, tls, caching, web-server]
models: [sonnet, opus, gpt-6, gemini-3, glm-5]
version: 1.1.0
created: 2026-09-29
updated: 2026-12-13
author: ssrjkk
---
# Nginx reverse proxy

## When to Use

Use for HTTP reverse proxy configuration and verifying actual upstream behavior. This demo uses only loopback and unprivileged ports, with no TLS.

## Dependencies

```bash
nginx -v
```

## Quick Start

Save as `nginx.conf` in an empty directory. Start from that directory. Ports 18080 and 18081 must be free.

```nginx
pid nginx.pid;
error_log stderr notice;
events { worker_connections 32; }
http {
    access_log off;
    client_body_temp_path body;
    proxy_temp_path proxy;
    fastcgi_temp_path fastcgi;
    uwsgi_temp_path uwsgi;
    scgi_temp_path scgi;
    server {
        listen 127.0.0.1:18081;
        location = /healthz { root .; }
    }
    server {
        listen 127.0.0.1:18080;
        location / {
            proxy_pass http://127.0.0.1:18081;
            proxy_http_version 1.1;
            proxy_set_header Host $host;
            proxy_set_header X-Forwarded-For $remote_addr;
            proxy_set_header X-Forwarded-Proto $scheme;
            proxy_connect_timeout 2s;
            proxy_read_timeout 5s;
        }
    }
}
```

## Examples

```text
Edge proxy: set authoritative forwarding headers.
More hops: establish trusted proxy addresses before interpreting forwarded client metadata.
```

## Step-by-Step

1. Create a static fixture: `printf 'ready\n' > healthz`. Validate config with `nginx -p "$PWD/" -c nginx.conf -t`.
2. Run `nginx -p "$PWD/" -c nginx.conf -g 'daemon off;'` in one terminal, then `curl --fail http://127.0.0.1:18080/healthz` in another. Stop the foreground process after the test.
3. Keep upstream connection/read limits intentional; read timeout is between successive reads, not an end-to-end deadline.
4. At a public edge review TLS, host policy, access logs, headers, and capacity separately; do not copy the demo into production unchanged.

## Validation

Check both nginx -t and the exact response body through loopback. No external ingress, TLS, header propagation at the receiving application, load balancing, or performance tested.

## Troubleshooting

Config tests pass but proxy responds 502/504: compare upstream availability with error logs and timeout behavior. Review URI handling: proxy_pass with and without a URI has different path semantics.

## Primary Sources

- [Nginx proxy_pass and headers](https://nginx.org/en/docs/http/ngx_http_proxy_module.html#proxy_pass)
- [Nginx command-line switches](https://nginx.org/en/docs/switches.html)
