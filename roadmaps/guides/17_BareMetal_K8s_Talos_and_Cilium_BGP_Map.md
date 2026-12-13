# Карта 17: Bare-metal Kubernetes: Talos, Cilium BGP и хранилище

Сначала зафиксируйте границы стенда: управление узлами, выделение IP, распространение маршрутов и сохранность данных проверяются отдельно. Наличие Kubernetes не решает ни одну из этих задач автоматически.

## 1. Talos Linux

Talos управляет конфигурацией узлов через API и `talosctl`, а не через привычное редактирование хоста по SSH. Это меняет рабочий процесс, но не доказывает защиту: нужны доступ к управлению с минимальными правами, план обновлений, резервное копирование и проверка восстановления. Режим первоначальной конфигурации и обычное аутентифицированное управление различаются.

## 2. Выделение адреса и анонс в Cilium

- LB IPAM выделяет адрес из подходящего пула, но не анонсирует его. BGP Control Plane объявляет выбранные маршруты; он не реализует саму передачу пакетов.
- Для поддерживаемого BGP v2 проверяйте ресурсы `CiliumBGPClusterConfig`, `CiliumBGPPeerConfig` и `CiliumBGPAdvertisement` по вашей версии. Не копируйте прежний `CiliumBGPPeeringPolicy` в новые версии.
- Не обещайте ECMP, доступность или автоматический failover: они зависят от маршрутизаторов, объявлений, политик сервиса и проверки потери узла. L2 и BGP требуют разных предпосылок. Не включайте учебные анонсы в действующей сети.

## 3. Хранилище

| Подход | Что проверять |
| --- | --- |
| Rook/Ceph | Тип интерфейса (RBD, CephFS или RGW), реальные домены отказа, резерв свободного места, деградацию и восстановление. |
| Longhorn | Блочное хранилище и размещение реплик. Уточните задержку записи, поведение при отказе узла и отдельное восстановление из бэкапа. |
| Local PV и локальные провижинеры | Привязку тома к узлу и действия при его отказе. Репликация на уровне приложения не заменяет проверяемое восстановление. |

Не выбирайте по универсальному числу узлов или скорости сети. Начните с требований нагрузки, SLO и допустимого окна потери данных.

## 4. Офлайн-проверка учебного плана адресов

Сохраните `verify_pool.py` и выполните `python3 verify_pool.py`. Используются IPv4-диапазоны документации; это не конфигурация для публикации маршрутов.

```python
from ipaddress import IPv4Address, IPv4Network


def validate_pool(pool: IPv4Network, occupied: list[IPv4Network], vip: IPv4Address) -> bool:
    return (
        not any(pool.overlaps(net) for net in occupied)
        and vip in pool
        and vip not in {pool.network_address, pool.broadcast_address}
    )


if __name__ == "__main__":
    pool = IPv4Network("192.0.2.0/28")
    vip = IPv4Address("192.0.2.5")
    if not validate_pool(pool, [IPv4Network("198.51.100.0/24")], vip):
        raise AssertionError("Expected valid documentation fixture")
    if validate_pool(pool, [IPv4Network("192.0.2.0/29")], vip):
        raise AssertionError("Overlapping plan must fail")
    print("Documentation pool checks OK")
```

Ожидайте `Documentation pool checks OK`. Политика исключения адресов сети и broadcast задана для этого /28 стенда; это не универсальный валидатор IPAM и не проверка Cilium, BGP или CSI.

[Talos: архитектура](https://docs.siderolabs.com/talos/v1.13/learn-more/architecture) · [Cilium: ресурсы BGP](https://docs.cilium.io/en/stable/network/bgp-control-plane/bgp-control-plane-configuration/) · [Cilium: LB IPAM](https://docs.cilium.io/en/stable/network/lb-ipam/) · [Kubernetes: локальный том](https://kubernetes.io/docs/concepts/storage/volumes/#local) · [RFC 5737](https://www.rfc-editor.org/rfc/rfc5737.html)
