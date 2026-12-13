---
name: nginx
description: "Настраивайте и проверяйте обратный HTTP-прокси Nginx, доступность upstream, таймауты и доверенные заголовки."
category: devops
tags: [nginx, devops, russian]
models: [sonnet, opus]
version: "1.0"
language: ru
original: nginx
author: ssrjkk
---
# Обратный прокси Nginx

## Когда использовать

Настройка HTTP-прокси и проверка реального ответа upstream. Демо слушает только loopback на непривилегированных портах, без TLS.

## Зависимости

```bash
nginx -v
```

## Быстрый старт

Сохраните `nginx.conf` в пустой папке и запускайте из неё. Порты 18080 и 18081 должны быть свободны.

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

## Примеры

```text
Пограничный прокси задаёт доверенные заголовки.
Для нескольких прокси сначала определите доверенные адреса, потом интерпретируйте переданный адрес клиента.
```

## Пошагово

1. Создайте файл: `printf 'ready\n' > healthz`. Проверьте конфигурацию: `nginx -p "$PWD/" -c nginx.conf -t`.
2. В одном терминале запустите `nginx -p "$PWD/" -c nginx.conf -g 'daemon off;'`, в другом `curl --fail http://127.0.0.1:18080/healthz`. После проверки остановите процесс.
3. Задайте осмысленные таймауты; read timeout измеряет паузу между чтениями, не полное время ответа.
4. Отдельно настройте TLS, политику имён, журналирование, заголовки и нагрузку. Не переносите учебную конфигурацию в продакшен без изменений.

## Проверка

Проверяйте nginx -t и точное тело ответа через loopback. Внешний ingress, TLS, передача заголовков до приложения, балансировка и производительность не покрываются.

## Устранение неполадок

Если nginx -t успешен, но ответ 502/504, проверьте upstream, журнал и таймауты. proxy_pass с URI и без URI по-разному формирует путь.

## Первоисточники

- [Nginx proxy_pass and headers](https://nginx.org/en/docs/http/ngx_http_proxy_module.html#proxy_pass)
- [Nginx command-line switches](https://nginx.org/en/docs/switches.html)
