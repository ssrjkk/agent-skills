---
name: istio
description: "Configure Istio routing and verify that canary routes refer to the expected Service and DestinationRule subsets."
category: devops
tags: [istio, devops, russian]
models: [sonnet, opus]
version: "1.0"
language: ru
original: istio
author: ssrjkk
---
# Istio Traffic Routing

## Когда использовать

Используйте маршрутизацию mesh для межсервисной политики или измеряемого canary. Сначала проверьте Kubernetes Service и метки версий без функций mesh.

## Быстрый старт

Сохраните как `reports.yaml`. Пример ожидает namespace demo, Service reports и готовые pod с метками версий. Офлайн-анализ только двух ресурсов может предупредить об отсутствующем Service; полный анализ проводите на разрешённом комплекте манифестов.

## Примеры

<!-- devops-contract-smoke -->
```yaml
apiVersion: networking.istio.io/v1
kind: DestinationRule
metadata:
  name: reports
  namespace: demo
spec:
  host: reports.demo.svc.cluster.local
  subsets:
    - name: stable
      labels:
        version: stable
    - name: candidate
      labels:
        version: candidate
---
apiVersion: networking.istio.io/v1
kind: VirtualService
metadata:
  name: reports
  namespace: demo
spec:
  hosts:
    - reports.demo.svc.cluster.local
  http:
    - route:
        - destination:
            host: reports.demo.svc.cluster.local
            subset: stable
          weight: 90
        - destination:
            host: reports.demo.svc.cluster.local
            subset: candidate
          weight: 10
```

```bash
istioctl analyze --use-kube=false reports.yaml
```

## Пошаговая проверка

Повторяйте полное имя хоста в политике маршрутизации и описании subset. Сверьтесь с версиями API установленной mesh. Проверяйте результат 90/10 на достаточной выборке и по телеметрии; веса не дают гарантии для одного клиента.

## Валидация

Проверьте совпадение host/subset, метки версий и сумму весов 100. Во временной mesh убедитесь, что есть готовые endpoints обоих subset, и сравните замеры с настройкой: совпадение селектора не доказывает доставку трафика.

## Ограничения

Пример не настраивает авторизацию или mTLS и не проверяет живую маршрутизацию. При необходимости откатывайте маршрутизацию независимо от выкатов pod. Не дублируйте повторы на нескольких уровнях; измеряйте эффект и согласуйте тайм-ауты.

## Источники

- [VirtualService](https://istio.io/latest/docs/reference/config/networking/virtual-service/)
- [DestinationRule](https://istio.io/latest/docs/reference/config/networking/destination-rule/)
- [Istio analyze](https://istio.io/latest/docs/ops/diagnostic-tools/istioctl-analyze/)
