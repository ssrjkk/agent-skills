---
name: docker
description: "Build and verify small least-privilege Docker images for predictable local and release behavior."
category: devops
tags: [docker, devops, russian]
models: [sonnet, opus]
version: "1.0"
language: ru
original: docker
author: ssrjkk
---
# Docker Images & Runtime

## Когда использовать

Используйте Docker для воспроизводимой упаковки приложения и зависимостей, а не для установления доверия к небезопасному коду. Пример отдаёт только тестовую папку `public` и публикует порт на loopback.

## Быстрый старт

Сохраните как `Dockerfile`, создайте тестовый файл и соберите образ из рабочей папки. Нужен Docker Engine или Desktop с активным демоном; загрузке базового образа может понадобиться Интернет. Для неизменяемого релиза закрепите проверенный digest и автоматизируйте обновления.

## Примеры

<!-- devops-contract-smoke -->
```dockerfile
FROM python:3.12-slim
WORKDIR /app
COPY --chown=10001:10001 public/ /app/public/
USER 10001:10001
EXPOSE 8080
CMD ["python", "-m", "http.server", "8080", "--bind", "0.0.0.0", "--directory", "/app/public"]
```

```bash
mkdir -p public
printf 'fixture OK\n' > public/index.html
docker build -t catalog-fixture .
docker run --rm -p 127.0.0.1:8080:8080 catalog-fixture
# In a second terminal: curl --fail http://127.0.0.1:8080/
```

## Пошаговая проверка

Сократите контекст сборки и исключите секреты через `.dockerignore`. Используйте exec-форму CMD, WORKDIR и непривилегированного пользователя, если приложение это допускает. Для согласованных build-секретов используйте механизм BuildKit, не записывайте их в слои, ARG или метаданные окружения.

## Валидация

Проверьте ответ HTTP и пользователя процесса в разрешённом локальном контейнере. Линтер проверяет Dockerfile и частые ошибки, но не доказывает работу демона, монтирование, изоляцию ядра и сетевую доступность.

## Ограничения

Если контейнер сразу завершился, сначала посмотрите код возврата и логи. Не очищайте все ресурсы ради диагностики: определите нужный образ или контейнер. Демонстрационный HTTP-сервер Python не предназначен для продакшена.

## Контроль сборки

- Храните редактируемые файлы приложения отдельно от сгенерированного образа.
- Проверьте, что `EXPOSE` соответствует порту процесса; сам по себе он не публикует порт.
- Привязка к `127.0.0.1` ограничивает доступ с хоста; внутри контейнера приложение слушает все его интерфейсы.
- После изменения базового образа повторите lint, сборку и запрос на том же тестовом наборе.
- Удаляйте только временный контейнер и образ этого упражнения, когда они больше не нужны.

## Источники

- [Dockerfile reference](https://docs.docker.com/reference/dockerfile/)
- [Build best practices](https://docs.docker.com/build/building/best-practices/)
- [Port publishing](https://docs.docker.com/engine/network/port-publishing/)
