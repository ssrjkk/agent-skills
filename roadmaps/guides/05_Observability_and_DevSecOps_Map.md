# Карта 05 (Расширенная): Observability и DevSecOps

## 1. Мониторинг и Сбор Метрик
- [ ] **Концепции и методологии:**
  - **Four Golden Signals** (Задержка, Трафик, Ошибки, Насыщение).
  - **RED** (Rate, Errors, Duration — для микросервисов) и **USE** (Utilization, Saturation, Errors — для аппаратных ресурсов).
- [ ] **Prometheus и VictoriaMetrics:**
  - Архитектура сбора данных (Pull-модель), `ServiceMonitor` и `PodMonitor` — CRD Prometheus Operator, а не встроенные ресурсы Prometheus/Kubernetes. Для VictoriaMetrics проверяйте поддержку собственных CRD или настройки совместимости.
  - Типы метрик: `Counter` (счетчик), `Gauge` (текущее значение), `Histogram` (распределение по бакетам), `Summary`.
  - **PromQL на практике:** вычисляйте `rate()` счётчиков до агрегации, чтобы видеть сбросы. Обычно используйте `rate` для алертов, `irate` для быстрых изменений на графике. Для классической гистограммы сохраняйте `le` при агрегации бакетов для `histogram_quantile()`; у native histogram другое выражение.
  - Масштабирование хранения метрик: **VictoriaMetrics** (Single/Cluster) или **Thanos** / **Mimir** для долгосрочного хранения, в зависимости от схемы развёртывания; федерация и долговременное хранение не одно и то же.
- [ ] **Визуализация и Уведомления:**
  - **Grafana:** проектирование дашбордов, использование переменных, смешанных источников данных, автоматический provisioning дашбордов через файлы конфигурации (As-Code).
  - **Alertmanager:** логика дедупликации, группировки, подавления алертов (`inhibit_rules`) и маршрутизации нотификаций в Telegram, Slack, PagerDuty. Борьба с Alert Fatigue.

## 2. Централизованные логи и Трассировка
- [ ] **Логирование:**
  - Требования к структурированным логам (согласуйте версионируемую схему и стабильные имена полей. У лога вне трассы может не быть `trace_id`; не добавляйте поддельный ID. Не пишите секреты или сырые персональные данные).
  - Современный легковесный стек: **Grafana Loki** + агенты **Vector** / **Fluent Bit** (индексирование меток вместо текста; не используйте `trace_id` или `request_id` как индексируемые метки. Ресурсы зависят от нагрузки, язык запросов **LogQL**).
  - Полнотекстовый поиск под высокую нагрузку: стек **OpenSearch** / **ELK**.
- [ ] **Распределенная трассировка (Distributed Tracing):**
  - Стандарт **OpenTelemetry (OTel):** настройка OTel Collector, автоматическая и ручная инструментация кода приложений, передача контекста трассировки через HTTP-заголовки (W3C Trace Context).
  - Бэкенды хранения и анализа трейсов: **Grafana Tempo** или **Jaeger**. Связывайте логи и трейсы по `trace_id`, а от метрики к отдельной трассе переходите через exemplar, если его поддерживает стек. Не добавляйте ID трассы как метку метрики.

## 3. DevSecOps и Управление Секретами
- [ ] **Безопасное хранение секретов:**
  - Почему хранение паролей и токенов в Git запрещено.
  - **HashiCorp Vault:** секретные движки (KV v2, PKI, Database dynamic credentials), аутентификация клиентов через Kubernetes Auth Method / OIDC.
  - Синхронизация секретов в Kubernetes: **External Secrets Operator (ESO)** или инструменты шифрования манифестов в репозитории (**SOPS** / **Sealed Secrets**).
- [ ] **Безопасность цепочки поставок (Supply Chain Security):**
  - Сканирование репозиториев на утечки паролей и ключей с помощью **Gitleaks** и `trufflehog`.
  - Анализ контейнеров, файловой системы и IaC на уязвимости с помощью **Trivy** (в том числе конфигурация IaC) или **Grype** для известных уязвимостей пакетов в образах, файловых системах и SBOM; это не равнозначные IaC-анализаторы.
  - Статический анализ кода (SAST) через **SonarQube**, управление зависимостями (Dependabot / Renovate), генерация **SBOM** (Software Bill of Materials) и подпись образов через **Cosign** и проверка по нужной идентичности и digest; подпись сама по себе не гарантирует отсутствие уязвимостей.
- [ ] **Безопасность кластера Kubernetes:**
  - Настройка **RBAC** (Principle of Least Privilege: избегание использования `cluster-admin` для приложений).
  - Применение **Pod Security Standards** (профили `Privileged`, `Baseline`, `Restricted`).
  - Policy as Code: использование **Kyverno** или **OPA Gatekeeper** для автоматического отклонения манифестов (например, запрет образов с тегом `:latest`, проверка наличия лимитов ресурсов, запрет запуска от root).
  - Runtime-безопасность: **Falco** или **Tetragon** для детекции подозрительной активности на основе eBPF.

## Локальная приёмка: правило Prometheus без сервера

Сохраните фрагменты как `alerts.yml` и `alerts.test.yml` в пустой папке. Выполните `promtool check rules alerts.yml`, затем `promtool test rules alerts.test.yml`. Только вымышленные временные ряды, без сборщика, токенов или отправки уведомлений.

<!-- map05-rules -->
```yaml
groups:
  - name: synthetic-fixture
    rules:
      - alert: SyntheticErrorRatioHigh
        expr: |
          (
            sum(rate(fixture_errors_total[3m]))
            /
            sum(rate(fixture_requests_total[3m]))
          ) > 0.1
          and
          sum(rate(fixture_requests_total[3m])) > 0
        for: 1m
```

<!-- map05-tests -->
```yaml
rule_files:
  - alerts.yml
evaluation_interval: 1m
tests:
  - name: errors above threshold fire
    interval: 1m
    input_series:
      - series: fixture_requests_total
        values: "0+100x8"
      - series: fixture_errors_total
        values: "0+20x8"
    alert_rule_test:
      - eval_time: 6m
        alertname: SyntheticErrorRatioHigh
        exp_alerts: [{}]
  - name: errors below threshold do not fire
    interval: 1m
    input_series:
      - series: fixture_requests_total
        values: "0+100x8"
      - series: fixture_errors_total
        values: "0+5x8"
    alert_rule_test:
      - eval_time: 6m
        alertname: SyntheticErrorRatioHigh
        exp_alerts: []
  - name: zero traffic does not fire threshold alert
    interval: 1m
    input_series:
      - series: fixture_requests_total
        values: "0+0x8"
      - series: fixture_errors_total
        values: "0+0x8"
    alert_rule_test:
      - eval_time: 6m
        alertname: SyntheticErrorRatioHigh
        exp_alerts: []
```

Критерий: всплеск ошибок активирует правило, низкая доля и нулевой трафик не активируют его. Нулевой или отсутствующий трафик не означает здоровье сервиса: наличие данных и доступность целей требуют отдельных сигналов. Этот прогон не проверяет Alertmanager, маршрутизацию и продуктивный pipeline.

### Источники

- [Prometheus: функции запросов, rate и irate](https://prometheus.io/docs/prometheus/latest/querying/functions/)
- [Prometheus: unit-тестирование правил](https://prometheus.io/docs/prometheus/latest/configuration/unit_testing_rules/)
- [Prometheus Operator: ServiceMonitor и PodMonitor](https://prometheus-operator.dev/docs/developer/getting-started/)
- [Grafana Loki: кардинальность меток](https://grafana.com/docs/loki/latest/get-started/labels/cardinality/)
- [OpenTelemetry: модель данных логов](https://opentelemetry.io/docs/specs/otel/logs/data-model/)
- [Sigstore: проверка подписей](https://docs.sigstore.dev/cosign/verifying/verify/)
