# Карта 07: DevOps-пет-проект с проверяемой поставкой

Не «production-grade» по списку технологий, а небольшой сервис с доказательствами: контракт, сборка, способ отката и известные ограничения. Начните локально, без облачных учётных записей и публикации.

## 1. Контракт и локальный контрольный прогон

Сохраните блок как `blueprint.py`, запустите `python3 blueprint.py` (Python 3.10+). Проба процесса и отсутствующий маршрут проверяются через настоящий HTTP на loopback, с временным портом. После прогона сервер закрывается.

```python
import json
from http.client import HTTPConnection
from http.server import BaseHTTPRequestHandler, HTTPServer
from threading import Thread


class Handler(BaseHTTPRequestHandler):
    def do_GET(self) -> None:
        ok = self.path == "/health"
        payload = {"status": "ok"} if ok else {"error": "not_found"}
        body = json.dumps(payload).encode("utf-8")
        self.send_response(200 if ok else 404)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


def check() -> None:
    with HTTPServer(("127.0.0.1", 0), Handler) as server:
        worker = Thread(target=server.serve_forever)
        worker.start()
        try:
            port = int(server.server_address[1])
            for route, expected in [
                ("/health", (200, {"status": "ok"})),
                ("/missing", (404, {"error": "not_found"})),
            ]:
                conn = HTTPConnection("127.0.0.1", port, timeout=2)
                try:
                    conn.request("GET", route)
                    reply = conn.getresponse()
                    actual = (reply.status, json.loads(reply.read()))
                    if reply.getheader("Content-Type") != "application/json" or actual != expected:
                        raise AssertionError((route, actual, expected))
                finally:
                    conn.close()
        finally:
            server.shutdown()
            worker.join()
    print("HTTP contract OK")


if __name__ == "__main__":
    check()
```

Контроль: `HTTP contract OK`; измените ожидаемый статус отсутствующего маршрута на 200 и проверьте, что тест падает. Это учебный HTTP-стенд, не сервер приложения для внешнего трафика, не Kubernetes-проба и не проверка базы.

## 2. Сборка и выпуск по мере необходимости

| Шаг | Что сделать | Что приложить |
| --- | --- | --- |
| Контейнер | Перенесите тот же контракт в отдельный процесс приложения. Используйте многостадийную сборку, только если нужны сборочные зависимости; запускайте непривилегированным пользователем. | Версия основы, digest образа, вывод запуска и повтор контракта. Не требуйте произвольных 40 МБ: сравните с вашей исходной сборкой. |
| CI | В чистом окружении поставьте фиксированные зависимости и прогоните тесты до публикации. Проверяйте отчёты по зависимостям и образу, а не только цвет бейджа. | Успешный лог и один отрицательный прогон, который остановил пайплайн. Не печатайте секреты. |
| Оркестрация | Если она нужна проекту, выделите локальный стенд. Разведите startup, readiness и liveness; не превращайте отказ внешней БД в повод перезапустить все реплики. | Доказательство, что неготовая реплика не получает обычный трафик, а восстановление возвращает её. |
| GitOps и доступ | Меняйте декларацию версии через проверяемый diff; отдельно продумайте обратимость миграций, доступность артефакта и границы доступа. | Лог возврата на предыдущую совместимую версию; укажите, что при миграции не откатывается автоматически. |
| Наблюдаемость | Для одного маршрута зафиксируйте скорость запросов, долю ошибок и распределение задержки. Добавьте тест оповещения в локальном журнале. | Временной ряд или запрос метрики с единицами и пометкой «локальный прогон». |

Terraform, Redis, отдельный воркер, Helm, Argo CD и бэкапы добавляйте при ясной потребности. IaC-план просматривайте отдельно; HPA требует источника метрик, а PDB не гарантирует отсутствие перебоев. Если добавили хранилище, подтвердите восстановление из копии отдельно от запуска приложения.

## 3. Портфолио

README должен давать проверяемый быстрый старт, схему одного запроса, версии и известные ограничения. Называйте выполненным только то, что подтверждено локальным логом или CI; отказоустойчивость, безопасность и нагрузку проверяйте отдельно.

[Docker: многостадийная сборка](https://docs.docker.com/build/building/multi-stage/) · [Kubernetes: пробы](https://kubernetes.io/docs/concepts/workloads/pods/probes/) · [OpenGitOps: принципы](https://opengitops.dev/)
