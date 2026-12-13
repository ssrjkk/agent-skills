# Карта 09: Диагностика инцидентов без догадок

Сначала зафиксируйте время и масштаб, затронутую версию, один обезличенный ID запроса и изменение, совпавшее с началом сбоя. Не принимайте совпадение за причину. В действующей системе любые изменения, доступ к логам и дальнейший сбор выполняются только по правилам команды. Пример ниже полностью локальный и учебный.

## 1. CrashLoopBackOff

Это повторные сбои с задержкой перед запуском контейнера, а не первопричина. Сопоставьте прежнее состояние контейнера, причину завершения и последние события. Если доступны, смотрите логи предыдущего контейнера, учитывая имя контейнера и возможное отсутствие сохранённых логов. Код 137 совместим с SIGKILL, но сам по себе не доказывает OOM; сверяйте `reason`, метрики памяти и события kubelet. Для кодов 126/127 сверяйте способ запуска, права и образ, а не угадывайте исправление.

## 2. 502/504 на шлюзе

По HTTP 502 означает некорректный ответ от upstream, 504 — что gateway вовремя не получил необходимого ответа. Привяжите код к журналу именно того шлюза, который его выдал, и определите фазу: DNS, connect/TLS, ожидание заголовков или ответ. Сверьте EndpointSlice, селекторы, порт назначения и состояние endpoints, если это Kubernetes.

Если сигнал только во время выката, исследуйте таймлайн readiness, обновление endpoints и завершение запросов. Универсального `sleep 5` нет: план дренирования и время grace period зависят от приложения и контроллера. Не повышайте тайм-ауты до выяснения узкого места.

## 3. Подозрение на исчерпание conntrack

Сверьте сообщение ядра и метрики `nf_conntrack_count` / `nf_conntrack_max` с моментом потери новых соединений. Рост счётчика без ошибок не доказывает исчерпания. Найдите, относится ли сигнал к тому же узлу или network namespace. Не меняйте системные лимиты и тайм-ауты по универсальному рецепту: сначала оцените память, типы соединений и обратимость изменения.

## 4. ImagePullBackOff и Pending

ImagePullBackOff означает повторяющийся сбой загрузки образа. Проверьте конкретное событие: название, digest или тег, доступ, registry и лимиты. Не выводите учётные данные. Pending не обязательно проблема scheduler: проверьте событие на недостаток ресурсов, несовместимые taints, PVC или другие зависимости. Не добавляйте узлы и не меняйте политику размещения без подтверждения причины.

## Практика: безопасная маршрутизация по вымышленным наблюдениям

Сохраните `triage.py` и запустите `python3 triage.py`. Здесь нет команд к кластеру или узлу. Функция выбирает, что проверить первым, а не ставит диагноз.

```python
def next_check(signal: str, detail: str = "") -> str:
    if signal == "CrashLoopBackOff":
        return "compare_previous_log_and_termination"
    if signal in {"502", "504"}:
        return "match_gateway_log_and_upstream_phase"
    if signal == "conntrack" and detail == "table full":
        return "compare_counter_limit_and_node"
    if signal == "ImagePullBackOff":
        return "read_image_pull_event"
    if signal == "Pending":
        return "read_scheduler_and_volume_events"
    return "collect_timestamp_and_scope"


if __name__ == "__main__":
    fixtures = [
        ("CrashLoopBackOff", "137", "compare_previous_log_and_termination"),
        ("502", "", "match_gateway_log_and_upstream_phase"),
        ("504", "", "match_gateway_log_and_upstream_phase"),
        ("conntrack", "table full", "compare_counter_limit_and_node"),
        ("ImagePullBackOff", "", "read_image_pull_event"),
        ("Pending", "", "read_scheduler_and_volume_events"),
        ("conntrack", "high count", "collect_timestamp_and_scope"),
        ("unknown", "", "collect_timestamp_and_scope"),
    ]
    for signal, detail, expected in fixtures:
        actual = next_check(signal, detail)
        if actual != expected:
            raise AssertionError((signal, detail, actual, expected))
    print(f"{len(fixtures)} synthetic triage cases OK")
```

Ожидайте `8 synthetic triage cases OK`. Уберите условие `detail == "table full"` и убедитесь, что случай с одним высоким счётчиком перестаёт проходить. Это контроль гипотез на синтетических строках, не прогон Kubernetes, Nginx или conntrack.

[Kubernetes: Debug Pods](https://kubernetes.io/docs/tasks/debug/debug-application/debug-pods/) · [Kubernetes: завершение Pod](https://kubernetes.io/docs/concepts/workloads/pods/pod-lifecycle/#pod-termination) · [RFC 9110: 502](https://www.rfc-editor.org/rfc/rfc9110.html#name-502-bad-gateway) · [RFC 9110: 504](https://www.rfc-editor.org/rfc/rfc9110.html#name-504-gateway-timeout) · [Linux: параметры nf_conntrack](https://docs.kernel.org/networking/nf_conntrack-sysctl.html)
