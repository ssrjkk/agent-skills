# Карта 14: Что проверять в инфраструктуре AI, eBPF и Wasm

Это карта решений на 2026–2027 годы, не прогноз adoption. Для любого пилота запишите версию, аппаратную и программную среду, сравниваемую альтернативу и условие отказа от миграции.

## 1. GPU и обслуживание моделей

- Kubernetes **DRA** стабилен с v1.34; совместимость конкретного драйвера, GPU и дополнительных возможностей проверяйте отдельно. Device plugin и DRA не взаимозаменяемы без проверки.
- MIG зависит от поддерживаемых моделей и конфигурации GPU; режимы совместного доступа не означают одинаковую изоляцию памяти или производительности.
- Scale-to-zero не гарантирует экономию: измерьте загрузку образа/модели, задержку первого ответа, очередь и отказы. Не смешивайте scale-to-zero приложения и освобождение узла.
- Для векторного поиска зафиксируйте набор, размерность, одинаковый фильтр и точный эталон; сравнивайте recall@k и задержку. Не считайте семантический кеш эквивалентом точного повторения запроса; изоляция прав и версий обязательна.

## 2. Профилирование и автоинструментация

- Непрерывный профиль — дополнительный сигнал, а не требование для всех команд. Возможность восстановить профиль после рестарта зависит от сбора, выгрузки, символизации и хранения.
- eBPF-автоинструментация зависит от версии ядра, полномочий, протоколов и рантайма. Проверяйте, что именно поддерживается и где нужен SDK; не обещайте все трейсы без изменения кода. Измеряйте накладные расходы и полноту сигналов в своих условиях.

## 3. Mesh и маршрутизация

- В Istio Ambient **ztunnel** ведает L4-обработкой; L7-политики требуют **waypoint**. Это не утверждение, что Istio выполняет mTLS в ядре через eBPF, и не описание другого продукта, например Cilium.
- Gateway API требует совместимой реализации; сверяйте поддерживаемые возможности, типы маршрутов и каналы выпуска ресурсов. Не приравнивайте завершение поддержки ingress-nginx к удалению API Ingress.
- Сравнивайте sidecar и ambient на одном наборе сценариев, с одинаковой политикой, p95 и потреблением ресурсов. Не переносите проценты экономии из чужой среды.

## 4. Альтернативы инструментов и переносимость

- **Terraform → OpenTofu:** проверяйте версии, провайдеры, бэкенд и формат состояния; наличие шифрования состояния не доказывает полную обратимость. Сохраните резервную копию и задайте план отката до смены инструмента.
- **Redis ↔ Valkey:** проверяйте лицензию конкретной версии и поведение команд клиента. У Redis Open Source 8 среди вариантов есть AGPLv3; название проекта не заменяет проверку лицензии и совместимости. Для оценки отличий используйте искусственные данные.
- **Vault → OpenBao:** сверяйте типы секретных движков, auth-плагины и версии миграционной процедуры, не копируйте рабочие секреты в испытательный контур.

## 5. Dagger и Wasm

- Dagger даёт программируемые пайплайны, но идентичность локального и CI-прогонов зависит от версий рантайма, архитектуры, доступа к сети и условий кеша.
- Для Wasm отдельно зафиксируйте runtime, доступные host-интерфейсы, загрузку/компиляцию, холодный и тёплый старт. Миллисекунды не являются универсальной гарантией. Сначала подтвердите корректность результата и определение границ времени.

## 6. Локальная приёмка: проверяем дизайн замера

Сохраните как `compare.py` и запустите `python compare.py`. Это проверка сравнимости отчётов на искусственных измерениях, не замер реальных Wasm- или контейнерных рантаймов. Пары представляют независимые опыты с заранее выбранными условиями.

<!-- map14-compare -->
```python
from dataclasses import dataclass, replace
from statistics import median


@dataclass(frozen=True)
class Sample:
    environment: str
    workload: str
    phase: str
    unit: str
    duration: tuple[int, ...]


def compare(baseline: Sample, candidate: Sample) -> float:
    def protocol(sample: Sample) -> tuple[str, str, str, str]:
        return sample.environment, sample.workload, sample.phase, sample.unit

    if protocol(baseline) != protocol(candidate):
        raise ValueError("different experiment conditions")
    if any(len(row.duration) < 3 or min(row.duration) <= 0 for row in (baseline, candidate)):
        raise ValueError("need three positive measurements per variant")
    return float(median(baseline.duration) - median(candidate.duration))


a = Sample("same-host", "local-fixture", "cold-start", "ms", (12, 11, 19))
b = replace(a, duration=(8, 10, 9))
assert compare(a, b) == 3.0
for incompatible in (replace(b, phase="warm"), replace(b, unit="us")):
    try:
        compare(a, incompatible)
    except ValueError:
        pass
    else:
        raise AssertionError("incompatible measurements were compared")
print("comparison protocol checked")
```

Критерий: сопоставимые записи дают медианную разницу 3 мс, другая фаза или единицы отклоняются. В настоящем пилоте добавьте контроль качества, точные версии сравниваемых реализаций, повторы и разброс; три синтетические записи показывают только механику.

### Источники

- [Kubernetes: Dynamic Resource Allocation](https://kubernetes.io/docs/concepts/resource-management/dynamic-resource-allocation/)
- [Grafana Beyla: требования и ограничения](https://grafana.com/docs/beyla/latest/requirements-and-security/requirements/)
- [Istio: ambient data plane](https://istio.io/latest/docs/ambient/architecture/data-plane/)
- [Gateway API: conformance](https://gateway-api.sigs.k8s.io/docs/conformance/)
- [OpenTofu: миграция с Terraform](https://opentofu.org/docs/intro/migration/)
- [Redis: варианты лицензии](https://redis.io/legal/licenses/)
- [OpenBao: migration](https://openbao.org/docs/guides/migration/)
- [Dagger: документация](https://docs.dagger.io/)
- [Wasmtime: настройка быстродействия](https://docs.wasmtime.dev/examples-fast-execution.html)
