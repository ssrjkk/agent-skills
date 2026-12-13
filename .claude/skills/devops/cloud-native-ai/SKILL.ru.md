---
name: cloud-native-ai
description: "Design Kubernetes inference serving and validate a minimal deployment and readiness contract before benchmarking models or GPUs."
category: devops
tags: [cloud-native-ai, devops, russian]
models: [sonnet, opus]
version: "1.0"
language: ru
original: cloud-native-ai
---
# Cloud-Native AI Serving

## Когда использовать

Выбирайте Kubernetes для инференса, когда нужны управляемые выкаты, размещение ресурсов и наблюдаемость. Синтетический HTTP-сервер ниже проверяет манифест и пробу, а не запускает модель.

## Быстрый старт

Сохраните как `inference-fixture.yaml`. Выполняйте серверный dry-run только в разрешённом кластере разработки. Примеру не нужны GPU, модель, секреты и внешние endpoint.

## Примеры

<!-- devops-contract-smoke -->
```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: inference-fixture
spec:
  replicas: 1
  selector:
    matchLabels:
      app: inference-fixture
  template:
    metadata:
      labels:
        app: inference-fixture
    spec:
      containers:
        - name: http
          image: python:3.12-slim
          command: ["python", "-m", "http.server", "8080", "--bind", "0.0.0.0", "--directory", "/tmp"]
          ports:
            - name: http
              containerPort: 8080
          readinessProbe:
            httpGet:
              path: /
              port: http
          resources:
            requests:
              cpu: 50m
              memory: 32Mi
---
apiVersion: v1
kind: Service
metadata:
  name: inference-fixture
spec:
  selector:
    app: inference-fixture
  ports:
    - port: 8080
      targetPort: http
```

```bash
kubectl apply --dry-run=server -f inference-fixture.yaml
```

## Пошаговая проверка

Разделяйте запуск, готовность и жизнеспособность: readiness допускает трафик, но не управляет ёмкостью. Для модели проверяйте готовность после загрузки весов и прогрева, затем измеряйте ошибки, время в очереди, токены/с и хвостовые задержки на типовых запросах.

## Валидация

Проверьте совпадение selector, именованный targetPort и путь пробы. Во временном namespace проверьте выкат и состав endpoints до отправки запросов. Для GPU отдельно проверьте драйвер, device plugin и имя расширенного ресурса: `nvidia.com/gpu` не универсальная конфигурация.

## Ограничения

Пример не доказывает готовность продакшена, HA, наличие GPU, масштабирование и SLA. Привязывайте выкат к проверенным качеству и задержкам, версионируйте модель, токенизатор и образ вместе, репетируйте откат. Requests и limits зависят от нагрузки.

## Источники

- [Kubernetes probes](https://kubernetes.io/docs/concepts/configuration/liveness-readiness-startup-probes/)
- [GPU scheduling](https://kubernetes.io/docs/tasks/manage-gpus/scheduling-gpus/)
- [Deployments](https://kubernetes.io/docs/concepts/workloads/controllers/deployment/)
