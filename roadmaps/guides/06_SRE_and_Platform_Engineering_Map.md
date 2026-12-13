# Карта 06 (Расширенная): SRE, Highload и Platform Engineering

## 1. Практики Site Reliability Engineering (SRE)
- [ ] **Управление надежностью:**
  - Разделение понятий **SLI** (метрика качества: например, доля успешных запросов быстрее 200мс), **SLO** (целевой показатель: 99.9% за скользящий месяц) и **SLA** (соглашение с описанными последствиями нарушения; финансовые последствия не обязательны).
  - **Error Budget (Бюджет ошибок):** концепция баланса между скоростью выпуска новых фич и стабильностью системы. Выбор окон и порогов по допустимой скорости расходования бюджета; пороги зависят от цели и характера трафика.
- [ ] **Культура инцидентов и устойчивость:**
  - Организация дежурств (On-call rotations), написание исчерпывающих Runbooks и Playbooks.
  - Проведение **Blameless Postmortems** (разбор полетов без поиска виновных, анализ факторов по хронологии и проверяемые действия с владельцами и сроками. Не сводите сложный сбой к одной причине).
  - **Chaos Engineering:** для этой карты только локальные синтетические сценарии с гипотезой, критерием остановки и планом восстановления.

## 2. Platform Engineering и Self-Service IDP
- [ ] Переход от ручной обработки тикетов силами DevOps к созданию внутренних платформ самообслуживания (Internal Developer Platforms).
- [ ] **Crossplane:** декларативное управление облачной инфраструктурой (БД, бакеты, очереди) прямо из манифестов Kubernetes с помощью концепций `XRD` (Composite Resource Definitions) и `Composition`, позволяющих разработчикам заказывать ресурсы через YAML-манифест.
- [ ] **Backstage:** создание единого портала разработчика (каталог микросервисов, шаблоны создания новых проектов с преднастроенным CI/CD и мониторингом по принципу Golden Paths).

## 3. Эксплуатация Stateful-систем (Highload DB & Queues)
- [ ] **PostgreSQL в продакшене:**
  - Высокая доступность и автомастер-фейловер: **Patroni** или оператор **CloudNativePG**.
  - Пулинг соединений: **PgBouncer** (режимы session, transaction, statement pooling) для ограничения соединений с БД; задайте пределы очереди и проверьте совместимость с режимом.
  - Резервное копирование и PITR (Point-in-Time Recovery) с помощью **WAL-G** или `pgBackRest` с обязательным регулярным тестированием восстановления.
  - Тюнинг и диагностика: анализ медленных запросов (`pg_stat_statements`, `EXPLAIN (ANALYZE, BUFFERS)` на изолированных данных: ANALYZE выполняет запрос), настройка параметров памяти (`shared_buffers`, `work_mem`, `effective_cache_size`) и параметров `autovacuum`.
- [ ] **Кэширование и Очереди сообщений:**
  - **Redis / Valkey:** стратегия репликации, персистентность (RDB vs AOF), обеспечение высокой доступности через Redis Sentinel и масштабирование через Redis Cluster.
  - **Apache Kafka:** устройство топиков, партиций, фактора репликации и изменяемого множества реплик в синхронизации (ISR), управление consumer groups, мониторинг Consumer Lag, эксплуатация в Kubernetes через оператор **Strimzi**.
  - **RabbitMQ:** типы обмена (Exchanges), кворумные очереди (Quorum Queues), настройка Dead Letter Exchanges (DLX) для перенаправления сообщений при определённых событиях; DLX не гарантирует доставку или повторы сам по себе.

## 4. FinOps (Оптимизация затрат)
- [ ] Мониторинг утилизации ресурсов в Kubernetes через **Kubecost** или **OpenCost**.
- [ ] Использование Spot / Preemptible инстансов для допускающих прерывание задач; сравните цену с затратами на перезапуск.
- [ ] Right-sizing процессорных и оперативных ресурсов подов на основе исторических данных (VPA в режиме рекомендаций).

## Локальная приёмка: бюджет ошибок по двум окнам

Сохраните блок как `burn.py` и выполните `python burn.py` в пустой папке. SLO примера: 99,9% успешных учитываемых запросов. Входные значения вымышлены; порог 6 здесь только для упражнения. Короткое окно вложено в длинное: не складывайте их счётчики.

<!-- map06-burn -->
```python
from fractions import Fraction

BUDGET = Fraction(1, 1000)
THRESHOLD = 6


def burn(errors: int, total: int) -> Fraction | None:
    if not 0 <= errors <= total:
        raise ValueError("invalid counts")
    return Fraction(errors, total) / BUDGET if total else None


def decision(short: tuple[int, int], long: tuple[int, int]) -> str:
    short_rate, long_rate = burn(*short), burn(*long)
    if short_rate is None or long_rate is None:
        return "no data"
    if short_rate >= THRESHOLD and long_rate >= THRESHOLD:
        return "page"
    return "watch"


assert burn(30, 5_000) == 6
assert decision((30, 5_000), (600, 100_000)) == "page"
assert decision((30, 5_000), (300, 100_000)) == "watch"
assert decision((0, 0), (600, 100_000)) == "no data"
print("Two-window decision OK")
```

Критерий: оба окна на пороге дают `page`, краткий всплеск не даёт `page`, отсутствие трафика не считается успешным SLI. В реальной системе отдельно выберите окно SLO и пороги, классифицируйте учитываемые запросы и тестируйте частоту алертов и доставку. Пример этого не измеряет и ничего не отправляет.

### Источники

- [Google SRE: SLI, SLO и SLA](https://sre.google/sre-book/service-level-objectives/)
- [Google SRE Workbook: alerting on SLOs](https://sre.google/workbook/alerting-on-slos/)
- [Google SRE: культура postmortem](https://sre.google/sre-book/postmortem-culture/)
- [PgBouncer: матрица режимов и совместимости](https://www.pgbouncer.org/features.html)
- [PostgreSQL: Using EXPLAIN](https://www.postgresql.org/docs/current/using-explain.html)
- [RabbitMQ: Dead Letter Exchanges](https://www.rabbitmq.com/docs/dlx)
