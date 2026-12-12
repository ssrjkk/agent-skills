# Local Go observability lab / Локальная лаборатория наблюдаемости

This is a disposable teaching stack, not a production template. Host ports bind
only to IPv4 loopback, and PostgreSQL/Redis have no published ports. Use
[Docker Engine 28.0.0 or newer](https://docs.docker.com/engine/network/port-publishing/):
Docker documents weaker localhost isolation in older versions. Do not expose
this lab through a tunnel, a reverse proxy, or a shared/public Docker host.

Это стенд для локальных учебных данных, а не шаблон продакшена. Порты открываются
только на loopback, а PostgreSQL и Redis доступны лишь внутри сети Compose.
Используйте Docker Engine 28.0.0 или новее. Не публикуйте стенд через туннель,
прокси или на общем хосте.

From this directory / Из этой папки:

```sh
# Create once; refuse to overwrite existing lab credentials.
(
  set -euC
  umask 077
  postgres_password=$(openssl rand -hex 24)
  grafana_password=$(openssl rand -hex 24)
  printf 'LAB_POSTGRES_PASSWORD=%s\nLAB_GRAFANA_PASSWORD=%s\n' \
    "$postgres_password" "$grafana_password" > .env
)
docker compose config --quiet
docker compose up --build -d
curl --fail http://127.0.0.1:8080/healthz
docker compose down
```

- Grafana: `http://127.0.0.1:3000`, user `admin`, password from the private
  local `.env`. Do not commit or share the file.
- Prometheus: `http://127.0.0.1:9090`. Loki: `http://127.0.0.1:3100`.
- `docker compose down` preserves the PostgreSQL data volume. If reusing a
  volume created with an older password, changing the environment variable
  does not rotate the database password. Keep the existing credential until
  you rotate it in PostgreSQL; do not delete the volume if its data matters.

Пароль Grafana берётся из локального `.env`; не коммитьте этот файл. Остановка
Compose оставляет том PostgreSQL. Если том уже создан, изменение переменной
окружения не меняет пароль существующей базы: его нужно сменить отдельно,
не удаляя данные.
