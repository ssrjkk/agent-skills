---
name: k8s-baremetal-multicluster
description: "Планируйте адресацию, выделение Service IP, маршрутизацию и миграции bare-metal и нескольких кластеров Kubernetes."
category: devops
tags: [kubernetes, bare-metal, talos, cilium, bgp, kubebuilder, backstage, vcluster]
models: [sonnet, opus, gpt-6, gemini-3, glm-5]
version: 1.1.0
created: 2026-10-28
updated: 2026-12-13
language: ru
original: k8s-baremetal-multicluster
author: ssrjkk
---
# Планирование bare-metal и нескольких кластеров Kubernetes

## Когда использовать

Проектируйте границы и адресацию до изменения платформы. Пример проверяет план адресов локально.

## Зависимости

```bash
python --version
```

## Быстрый старт

Сохраните как `demo.py`, запустите `python demo.py`. Ввод CIDR строгий: случайно заданные биты хоста не исправляются молча.

```python
from ipaddress import ip_network
from itertools import combinations

def overlapping_pool_names(pools: dict[str, str]) -> list[tuple[str, str]]:
    networks = [(name, ip_network(cidr, strict=True)) for name, cidr in pools.items()]
    return [
        (left_name, right_name)
        for (left_name, left), (right_name, right) in combinations(networks, 2)
        if left.version == right.version and left.overlaps(right)
    ]

assert overlapping_pool_names({"west": "10.40.0.0/16", "east": "10.41.0.0/16"}) == []
assert overlapping_pool_names({"west": "10.40.0.0/16", "new": "10.40.8.0/24"}) == [("west", "new")]
print("CIDR allocation plan OK")
```

## Примеры

```text
Запись плана: кластер, сети Pod/Service, владелец VIP, правила пиринга, топология хранилища, ответственный за откат.
```

## Пошагово

1. Составьте список маршрутизируемых сетей, управленческих интерфейсов и сетей Pod/Service. Соблюдайте требования своего CNI и не допускайте пересечений там, где сети совместно маршрутизируются.
2. Отдельно выберите, кто выделяет адрес Service и кто его анонсирует. Выделенный VIP не доказывает, что маршрут принят.
3. При замене kube-proxy используйте документацию своей версии Talos/Cilium по доступу к API при запуске. Не выключайте рабочий слой без плана миграции.
4. До миграции проверьте приём маршрутов, endpoints и переключение в тестовой среде. При выборе хранилища учтите восстановление и привязку локальных дисков к узлам.

## Проверка

Локальный тест покрывает раздельные сети и вложенное пересечение. Talos, Cilium, BGP, переключение, скорость развёртывания и хранилище не проверяются.

## Устранение неполадок

VIP недоступен: раздельно проверьте выделение адреса, получение маршрута на маршрутизаторе и готовность endpoints. Сохраните отдельный доступ для управления и отката.

## Первоисточники

- [Cilium Cluster Mesh prerequisites](https://docs.cilium.io/en/stable/network/clustermesh/clustermesh/)
- [Cilium BGP Control Plane](https://docs.cilium.io/en/stable/network/bgp-control-plane/bgp-control-plane/)
- [Talos Cilium setup](https://www.talos.dev/latest/kubernetes-guides/network/deploying-cilium/)
