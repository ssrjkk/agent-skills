# Карта 04 (Расширенная): Kubernetes и Облачная Архитектура

## 1. Архитектура Kubernetes (Под капотом)
- [ ] **Control Plane компоненты:**
  - `kube-apiserver`: центральная точка входа, аутентификация, авторизация (RBAC), обработка запросов через Mutating и Validating Admission Webhooks.
  - `etcd`: KV-хранилище на базе Raft. Для etcd 3.6 снимок создаёт `etcdctl snapshot save`, а восстановление выполняет `etcdutl snapshot restore`. Проверяйте восстановление отдельно на резервном окружении, а не на действующих членах кластера.
  - `kube-scheduler`: алгоритмы фильтрации (Filtering) и взвешивания/оценки (Scoring) нод для размещения подов.
  - `kube-controller-manager`: набор контроллеров (Node Controller, ReplicaSet Controller, Endpoint Controller), реализующих цикл реконсиляции (Reconciliation Loop).
- [ ] **Worker Node компоненты:**
  - `kubelet`: агент ноды, общающийся с Container Runtime через CRI, управление жизненным циклом подов, запуск статических подов (Static Pods).
  - `kube-proxy`: поддержка сетевой абстракции сервисов (например, iptables или nftables; IPVS устарел начиная с Kubernetes 1.35. Удаляйте kube-proxy только при явно поддерживаемой и настроенной замене).

## 2. Рабочие нагрузки и управление размещением
- [ ] Жизненный цикл `Pod`, использование `initContainers` для подготовки окружения, `ephemeralContainers` для отладки работающих подов без перезапуска (`kubectl debug`).
- [ ] Контроллеры: `Deployment`, `StatefulSet` (гарантии стабильных сетевых имен через Headless Service и постоянных дисков для БД), `DaemonSet` (деплой агентов мониторинга/логирования на каждую ноду), `Job` / `CronJob`.
- [ ] **Надежность и отказоустойчивость:**
  - Пробы состояния: `startupProbe` (для тяжелых приложений), `livenessProbe` (перезапуск зависшего контейнера), `readinessProbe` (пометка неготовности для обычной маршрутизации Service; в EndpointSlice endpoint может сохраниться с `ready: false`).
  - Ресурсы и изоляция: настройка `resources.requests` (используется шедулером для выделения места) и `resources.limits` (жесткое ограничение cgroups: троттлинг CPU и OOM Kill по памяти). Классы QoS: `Guaranteed`, `Burstable`, `BestEffort`.
- [ ] **Продвинутый шедулинг:**
  - Размещение подов: `nodeSelector`, `Node Affinity`, `Pod Affinity` и `Pod Anti-Affinity` (разнос критических реплик по разным стойкам/нодам).
  - Ограничения и вытеснение: `Taints & Tolerations`, `Topology Spread Constraints`.
  - Обеспечение плавных обновлений: **`PodDisruptionBudget` (PDB)** ограничивает добровольные эвикции через Eviction API, но не гарантирует доступность при авариях и не управляет стратегией rolling update Deployment, хук `preStop` выполняется внутри периода завершения, а не добавляет к нему время; корректность закрытия активных соединений проверяйте отдельно.

## 3. Сеть и Хранение в Kubernetes
- [ ] **Сетевые плагины (CNI):**
  - **Cilium**: сетевые функции на базе eBPF; задержки и расходы зависят от настроек и нагрузки, замена `kube-proxy`, L7 сетевые политики, прозрачное шифрование трафика между нодами через WireGuard, инструмент визуализации Hubble.
  - **Calico**: работа в режимах BGP routing или инкапсуляции IPIP/VXLAN, сетевые политики.
- [ ] **Сетевые абстракции:**
  - Типы сервисов: `ClusterIP`, `Headless Service`, `NodePort`, `LoadBalancer`.
  - Входящий трафик: ресурс `Ingress` остаётся в API, но конкретный проект Kubernetes `ingress-nginx` завершил поддержку. Для нового развёртывания выберите поддерживаемый контроллер; **Gateway API** (`GatewayClass`, `Gateway`, `HTTPRoute` с поддержкой разделения трафика и фильтрации).
  - Изоляция: `NetworkPolicy` (проверьте поддержку CNI; входящие и исходящие правила действуют отдельно, после default deny явно проверьте требуемый DNS и разрешённые потоки).
  - `CoreDNS`: тюнинг и кэширование запросов (`NodeLocal DNSCache`), борьба с проблемой `ndots:5`.
- [ ] **Хранение данных (Storage):**
  - Абстракции `PersistentVolume` (PV), `PersistentVolumeClaim` (PVC), `StorageClass`. Динамический провижининг дисков через интерфейс **CSI** (Container Storage Interface), снимки томов зависят от CSI-драйвера и установленных компонентов snapshot API; отдельно проверяйте восстановление.

## 4. Шаблонизация и Автомасштабирование
- [ ] **Helm и Kustomize:**
  - Создание собственных Helm-чартов: структура `Chart.yaml`, `values.yaml`, шаблонизатор Go templates, использование вспомогательных шаблонов (`helpers.tpl`), хуки и управление зависимостями.
  - Управление конфигурациями без шаблонизации через **Kustomize** (пакеты `base` и окружения `overlays`, патчи манифестов).
- [ ] **Автомасштабирование:**
  - Горизонтальное масштабирование подов: `HPA` (через API метрик; для CPU utilization нужны корректные requests, для метрик Prometheus — соответствующий адаптер).
  - Масштабирование по внешней очереди: **KEDA** (Kubernetes Event-driven Autoscaling — масштабирование по количеству сообщений в Kafka/RabbitMQ по настройке scaler. Для HTTP проверьте отдельное решение и семантику буферизации, а не ожидайте встроенного универсального RPS-триггера).
  - Масштабирование узлов кластера: **Karpenter** (быстрый провижининг инстансов под требования подов) или стандартный `Cluster Autoscaler`.

## 5. Облачные провайдеры (AWS / GCP / Yandex Cloud)
- [ ] Управление доступом (IAM): принцип наименьших привилегий, интеграция ролей облака с сервисными аккаунтами Kubernetes (AWS IRSA / Pod Identity, GCP Workload Identity).
- [ ] Проектирование сети в облаке: топология VPC (публичные/приватные подсети), NAT Gateway, VPC Peering, Transit Gateway, настройка балансировщиков (ALB/NLB).
- [ ] Управляемые сервисы: объектное хранилище S3 (политики доступа, правила жизненного цикла), управляемые базы данных (Managed PostgreSQL), службы управления ключами шифрования (KMS).

## Локальная приёмка: проводка Service → Deployment

Сохраните первый блок как `objects.json`, второй как `check.py`. Выполните `python check.py` из той же папки. Стенд не подключается к Kubernetes, не загружает образ и не создаёт ресурсы.

<!-- map04-objects -->
```json
{
  "deployment": {
    "apiVersion": "apps/v1",
    "kind": "Deployment",
    "metadata": {"name": "map04"},
    "spec": {
      "selector": {"matchLabels": {"app": "map04"}},
      "template": {
        "metadata": {"labels": {"app": "map04"}},
        "spec": {
          "containers": [{
            "name": "web",
            "image": "example.invalid/local-only:1",
            "ports": [{"name": "http", "containerPort": 8080}],
            "readinessProbe": {"httpGet": {"path": "/ready", "port": "http"}}
          }]
        }
      }
    }
  },
  "service": {
    "apiVersion": "v1",
    "kind": "Service",
    "metadata": {"name": "map04"},
    "spec": {
      "selector": {"app": "map04"},
      "ports": [{"port": 80, "targetPort": "http"}]
    }
  }
}
```

<!-- map04-check -->
```python
import json
from pathlib import Path

objects = json.loads(Path("objects.json").read_text(encoding="utf-8"))
deployment = objects["deployment"]["spec"]
labels = deployment["template"]["metadata"]["labels"]
container, = deployment["template"]["spec"]["containers"]
service = objects["service"]["spec"]
service_port, = service["ports"]
ports = {port["name"]: port["containerPort"] for port in container["ports"]}
probe = container["readinessProbe"]["httpGet"]

assert labels == deployment["selector"]["matchLabels"] == service["selector"]
assert probe == {"path": "/ready", "port": service_port["targetPort"]}
assert ports[service_port["targetPort"]] == 8080
print("Service and readiness contract OK")
```

Затем замените `targetPort` или одну из меток в копии JSON: проверка должна завершиться ошибкой. Это проверка связей в конкретной паре объектов, не проверка работы probe, шлюза, CNI или API-сервера.

### Источники

- [Kubernetes: retirement проекта ingress-nginx](https://kubernetes.io/blog/2025/11/11/ingress-nginx-retirement/)
- [etcd 3.6: восстановление снимка](https://etcd.io/docs/v3.6/op-guide/recovery/)
- [Kubernetes: Service и kube-proxy](https://kubernetes.io/docs/reference/networking/virtual-ips/)
- [Kubernetes: Pod disruptions и пределы PDB](https://kubernetes.io/docs/concepts/workloads/pods/disruptions/)
- [Kubernetes: startup, readiness и liveness probes](https://kubernetes.io/docs/concepts/workloads/pods/probes/)
- [Kubernetes: горизонтальное масштабирование](https://kubernetes.io/docs/concepts/workloads/autoscaling/horizontal-pod-autoscale/)
