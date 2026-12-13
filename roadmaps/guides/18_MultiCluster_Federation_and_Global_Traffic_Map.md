# Карта 18: Мультикластерная архитектура и глобальный трафик

Несколько кластеров могут сузить область отказа, но добавляют независимые циклы обновлений, сетевое управление, диагностику и издержки. Сначала запишите, какой отказ действительно требуется пережить и какие данные можно маршрутизировать в резервный регион.

## 1. Разделяйте плоскости

- **Cluster API:** декларативно управляет жизненным циклом кластеров. Нужны совместимые версии компонентов и инфраструктурный провайдер; одних объектов Cluster и MachineDeployment недостаточно. Учтите зависимость от management-кластера и документируйте его восстановление.
- **vCluster:** отдельные API и RBAC не равны отдельным узлам. В модели shared nodes workloads используют узлы хоста, и границы зависят от синхронизации, изоляции сети и конфигурации исполнения. Не обещайте секунды запуска, процент экономии или изоляцию «как на отдельных физических машинах».
- **Cilium Cluster Mesh:** межкластерная связность и обнаружение нуждаются в совместимой сети и явной политике. Для Cilium Global Services сверяйте `service.cilium.io/global` и модель `shared` в документации выбранной версии; не обещайте прозрачный failover базы данных.
- **DNS и GSLB:** публикация DNS-объектов и проверки здоровья различаются. Даже смена ответа DNS не переводит существующие соединения, и время переключения зависит от TTL, кешей и поведения клиентов. Не обещайте нулевой простой.

## 2. Безопасный расчёт поведения на бумаге

Выберите два условных региона и две категории запросов. Различайте «HTTP endpoint отвечает», «данные доступны в нужной зоне» и «готовность к записи». Для реального проекта задайте RTO/RPO как цели и измеряйте их на разрешённом стенде; упражнения по размещению данных не заменяют юридическую проверку.

## 3. Офлайн-практика: решение о резервном маршруте

Сохраните `route_policy.py` и выполните `python3 route_policy.py`. Это политика игрушечной модели, а не реализация DNS, Cluster Mesh или балансировщика.

```python
def target(primary_ready: bool, standby_ready: bool, standby_allowed: bool) -> str | None:
    if primary_ready:
        return "primary"
    if standby_ready and standby_allowed:
        return "standby"
    return None


if __name__ == "__main__":
    cases = [
        ((True, True, True), "primary"),
        ((False, True, True), "standby"),
        ((False, True, False), None),
        ((False, False, True), None),
    ]
    for inputs, expected in cases:
        if target(*inputs) != expected:
            raise AssertionError((inputs, expected))
    print("Route policy cases OK")
```

Ожидайте `Route policy cases OK`. Удалите проверку разрешения резерва: случай готового, но запрещённого региона должен упасть. Ничего не настраивайте у DNS-провайдера или в рабочих кластерах для этого прогона.

[Cluster API: введение](https://cluster-api.sigs.k8s.io/introduction.html) · [vCluster: изоляция](https://www.vcluster.com/docs/vcluster/overview/isolation) · [Cilium: Global Services](https://docs.cilium.io/en/stable/network/clustermesh/global-services/) · [ExternalDNS: описание проекта](https://kubernetes-sigs.github.io/external-dns/latest/)
