# Карта 03 (Расширенная): CI/CD, IaC и GitOps

## 1. Построение CI/CD пайплайнов (GitLab CI / GitHub Actions)
- [ ] **Архитектура и этапы пайплайна:**
  - Стандартный флоу: `Lint & Static Analysis` -> `Unit/Integration Tests` -> `Security Scans (SAST/Secrets)` -> `Build & Push Image` -> `CD Deployment`.
  - Оптимизация времени выполнения: кэширование зависимостей (`actions/cache`, GitLab cache), параллельное выполнение матричных тестов (`matrix strategy`), условие запуска джоб по измененным путям (`rules:changes` / `paths`).
  - Переиспользование кода в CI: использование Composite Actions и Reusable Workflows в GitHub Actions, механизмов `extends` и `include:project` в GitLab CI.
- [ ] **Раннеры и безопасность сборки:**
  - Развертывание собственных раннеров в Kubernetes (GitLab Runner Helm Chart, Actions Runner Controller — ARC).
  - Безопасная сборка образов без использования небезопасного Docker-in-Docker (DinD) с привилегированным режимом: рассмотрите поддерживаемый **rootless BuildKit** и требования изоляции раннера. Исходный GoogleContainerTools/kaniko архивирован; поддержку любого форка проверяйте отдельно.
  - **OIDC** использует краткоживущий токен для получения ограниченных учётных данных без постоянного облачного ключа в CI. Ограничивайте доверие по issuer, audience и subject.

## 2. Infrastructure as Code (Terraform / OpenTofu)
- [ ] **Концепции и синтаксис:**
  - Управление провайдерами, ресурсами (`resource`), источниками данных (`data`), входными переменными (`variable`), выходными данными (`output`) и локальными вычислениями (`locals`).
  - Управление потоком выполнения: аргументы `count` и `for_each`, динамические блоки (`dynamic`), использование встроенных функций (`templatefile`, `jsonencode`, `merge`).
- [ ] **Управление состоянием (State Management):**
  - Проверяйте S3-бэкенд по документации выбранной версии Terraform/OpenTofu и совместимость хранилища. Terraform поддерживает `use_lockfile`; блокировки DynamoDB в Terraform устарели. Согласуйте режим блокировок всех клиентов при миграции.
  - `terraform state list` читает состояние; `state mv`, `state rm` и импорт меняют его. Практикуйте на одноразовом окружении, сохраните резервную копию и проверьте план перед применением.
  - Масштабирование конфигураций: разделение по директориям или использование **Terragrunt** для управления DRY-конфигурациями и зависимостями между модулями.
- [ ] **Модульность и валидация:**
  - Проектирование универсальных версионируемых модулей инфраструктуры.
  - Проверка качества IaC-кода: `terraform fmt -check`, `terraform init -backend=false` и `terraform validate` (init реального проекта может загружать модули и провайдеры), статический анализ через `tflint`, сканирование безопасности через `Trivy config` / `Checkov`.
  - Автоматизация IaC в Pull Request через инструменты вроде **Atlantis** (автоматический запуск `terraform plan` в комментарии к PR и применение после аппрува).

## 3. Управление конфигурацией (Ansible)
- [ ] Организация репозитория: структура ролей, статический и динамический Inventory (например, интеграция с AWS EC2 API).
- [ ] Обеспечение идемпотентности плейбуков, использование `handlers` для перезапуска сервисов только при изменении конфигурации.
- [ ] Шаблонизация конфигурационных файлов с помощью `Jinja2`, управление переменными с учетом приоритетов (`group_vars`, `host_vars`).
- [ ] `ansible-vault` защищает данные на диске; при исполнении контролируйте вывод, `no_log` и артефакты. Ключ храните отдельно.
- [ ] Тестирование ролей в изолированных контейнерах с помощью `Molecule`. Сборка готовых золотых образов ОС (Golden Images) с помощью **Packer** + Ansible.

## 4. GitOps (ArgoCD / Flux)
- [ ] Принципы GitOps: декларативное описание всей инфраструктуры и приложений в Git, Pull-модель синхронизации кластера агентом вместо Push-деплоев из CI.
- [ ] **ArgoCD на практике:**
  - Сущности `Application` и **`ApplicationSet`** для автоматического развертывания множества приложений на один или десятки кластеров по паттернам генераторов (Git directories, clusters).
  - Паттерн **App of Apps** (родительское приложение управляет списком всех дочерних сервисов).
  - Использование Sync Waves и Sync Hooks (например, запуск миграций базы данных в хуке `PreSync` до обновления основного деплоя приложения).
  - Прогрессивная доставка (**Argo Rollouts**): реализация стратегий `Canary` и `Blue-Green` деплоев с явными условиями успеха, отказа и отсутствия данных в анализе метрик. Отмена rollout не откатывает Git или миграции данных.

## Локальная приёмка: проверка переменной Terraform

Сохраните блоки как `main.tf` и `replicas.tftest.hcl` в новой пустой папке. Пример не требует внешних провайдеров, облачных данных или бэкенда. Запустите Terraform 1.11+ командами `terraform fmt -check`, `terraform init -backend=false -input=false`, `terraform validate`, `terraform test`. Не запускайте `apply`: оба прогона только планируют.

<!-- map03-main -->
```hcl
terraform {
  required_version = ">= 1.11"
}

variable "replicas" {
  type = number

  validation {
    condition     = var.replicas >= 1 && floor(var.replicas) == var.replicas
    error_message = "Replicas must be a positive integer."
  }
}

output "requested_replicas" {
  value = var.replicas
}
```

<!-- map03-checks -->
```hcl
run "accept_minimum" {
  command = plan
  variables {
    replicas = 1
  }
  assert {
    condition     = output.requested_replicas == 1
    error_message = "The minimum replica count should pass through."
  }
}

run "reject_zero" {
  command = plan
  variables {
    replicas = 0
  }
  expect_failures = [var.replicas]
}
```

Критерий: оба теста проходят; первый проверяет выходное значение, второй ожидает отказ именно валидации входа. Это не проверяет удалённый state, раннер, контроллер GitOps или выпуск в облако.

### Источники

- [GitHub Actions: OIDC](https://docs.github.com/en/actions/concepts/security/openid-connect)
- [BuildKit: rootless mode](https://github.com/moby/buildkit/blob/master/docs/rootless.md)
- [Исходный проект GoogleContainerTools/kaniko](https://github.com/GoogleContainerTools/kaniko)
- [Terraform: S3 backend и блокировки](https://developer.hashicorp.com/terraform/language/backend/s3)
- [OpenTofu: S3 backend](https://opentofu.org/docs/language/settings/backends/s3/)
- [Terraform: тесты](https://developer.hashicorp.com/terraform/language/tests)
- [Argo Rollouts: анализ метрик](https://argoproj.github.io/argo-rollouts/features/analysis/)
