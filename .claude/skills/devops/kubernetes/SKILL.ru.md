---
name: kubernetes
description: "Развёртывайте приложения в Kubernetes и проверяйте пробы, селекторы, ресурсы и тестовую среду."
category: devops
tags: [kubernetes, devops, russian]
models: [sonnet, opus]
version: "1.0"
language: ru
original: kubernetes
author: ssrjkk
---
# Эксплуатация приложений в Kubernetes

## Когда использовать

Для развёртывания и проверки приложений. Локальный тест читает манифест. Запросы API и работу приложения проверяйте в своём тестовом контексте.

## Зависимости

```bash
python --version
```

## Быстрый старт

Сохраните как `deployment.json`. Проверьте JSON: `python -m json.tool deployment.json`. Обе пробы читают статическую страницу nginx, а не проверяют бизнес-зависимости.

```json
{
  "apiVersion": "apps/v1",
  "kind": "Deployment",
  "metadata": {"name": "status-page"},
  "spec": {
    "replicas": 1,
    "selector": {"matchLabels": {"app": "status-page"}},
    "template": {
      "metadata": {"labels": {"app": "status-page"}},
      "spec": {
        "automountServiceAccountToken": false,
        "containers": [{
          "name": "status",
          "image": "nginx:1.30.0",
          "ports": [{"name": "http", "containerPort": 80}],
          "startupProbe": {"httpGet": {"path": "/", "port": "http"}, "periodSeconds": 2, "failureThreshold": 30},
          "readinessProbe": {"httpGet": {"path": "/", "port": "http"}, "periodSeconds": 5},
          "resources": {"requests": {"cpu": "25m", "memory": "32Mi"}, "limits": {"memory": "128Mi"}}
        }]
      }
    }
  }
}
```

## Примеры

```text
Startup: откладывает другие пробы до первого успеха.
Readiness: определяет готовность к трафику Service.
Liveness: перезапускает зависший процесс; в примере не задана.
```

## Пошагово

1. Для взаимозаменяемого stateless-приложения используйте Deployment, для других задач выберите подходящий контроллер. Согласуйте селекторы и метки, замерьте ресурсы.
2. Для медленного старта задайте startup probe; readiness должна отражать готовность обслуживать запросы. Не привязывайте liveness к несвязанным внешним сбоям.
3. Ограничьте права, уберите ненужные учётные данные ServiceAccount, проверьте сетевые политики и секреты.
4. Проверьте контекст и namespace. Используйте серверный dry run для проверки admission в согласованной среде; после доставки наблюдайте rollout, endpoints и метрики.

## Проверка

Офлайн-проверка покрывает JSON, метки, ссылку на порт и структуру проб. API-сервер, образ, Service и rollout не запускаются.

## Устранение неполадок

Нет готовых реплик: проверьте события Pod, состояние проб и EndpointSlices. Разделите сбой планирования, инициализации и самой пробы.

## Первоисточники

- [Kubernetes probe semantics](https://kubernetes.io/docs/tasks/configure-pod-container/configure-liveness-readiness-startup-probes/)
- [Deployment and Pod selectors](https://kubernetes.io/docs/concepts/workloads/controllers/deployment/)
- [Server-side dry run](https://kubernetes.io/docs/reference/using-api/api-concepts/#dry-run)
