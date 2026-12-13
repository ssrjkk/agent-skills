---
name: terraform
description: "Provision infrastructure as code with Terraform: resources, modules, state, workspaces, and remote backends. Use for cloud resource management."
category: devops
tags: [terraform, devops, russian]
models: [sonnet, opus]
version: "1.0"
language: ru
original: terraform
author: ssrjkk
---
# Terraform

> Проверяйте конфигурацию без доступа к облаку и production state.

## Быстрый старт

Сохраните полный блок Python ниже как `demo.py` и запустите. Пример использует только синтетические данные.

```bash
python3 -I -S demo.py
```

## Когда использовать

- Используйте для декларативных ресурсов с понятной границей state, ревью и восстановлением.
- Для локальной практики возьмите terraform_data из встроенного провайдера вместо облачного ресурса.

## Практики

- Закрепляйте Terraform и поставщиков; проверяйте lockfile. Init без backend не гарантирует офлайн для внешних модулей и провайдеров.
- State и сохранённые планы чувствительны. Разделяйте доступ, блокировки и хранение по средам; не коммитьте state.
- Проверяйте модуль и план до apply. План без изменений не является аудитом безопасности или доступности.

## Зависимости

Python 3.11+ и стандартная библиотека; пакеты, ключи и сеть не нужны.

## Примеры

```python
def valid_replicas(value: object) -> bool:
    return type(value) is int and 1 <= value <= 3

assert all(valid_replicas(n) for n in (1, 2, 3))
assert not any(valid_replicas(n) for n in (0, 4, True, 2.5))

def desired_local_resource(replicas: int) -> dict[str, int]:
    if not valid_replicas(replicas):
        raise ValueError("replicas must be an integer from 1 to 3")
    return {"replicas": replicas}

assert desired_local_resource(2) == {"replicas": 2}
for invalid in (0, 4):
    try:
        desired_local_resource(invalid)
    except ValueError:
        pass
    else:
        raise AssertionError("out-of-bounds replicas")
print("local Terraform input precheck: PASS")
```

## Пошагово

1. Для нативного примера возьмите Terraform 1.6 или новее и пустой временный каталог без облачных ключей.
2. Сохраните main.tf и main.tftest.hcl, затем запустите fmt, init без backend, validate и test.
3. В тесте command=plan и нет облачного провайдера. Production state и apply/destroy не участвуют.
4. Для боевой среды сверяйте область плана и применяйте точный проверенный артефакт в защищённом окружении.

## Проверка

- Пример Python проверяет включительные границы входной переменной. Нативные команды приведены отдельно и требуют закреплённого Terraform.

## Диагностика

- Если validate проходит, а plan нет, проверьте входы, возможности провайдера и доступ к state. Проверьте блокировки и защищённую среду, прежде чем менять синтаксис.

## Нативный main.tf

Создайте файл во временном каталоге.

```hcl
terraform {
  required_version = ">= 1.6.0"
}

variable "replicas" {
  type    = number
  default = 2

  validation {
    condition     = var.replicas >= 1 && var.replicas <= 3 && floor(var.replicas) == var.replicas
    error_message = "replicas must be an integer from 1 to 3."
  }
}

resource "terraform_data" "local" {
  input = var.replicas
}
```

## Нативный main.tftest.hcl

Сохраните тест рядом с main.tf.

```hcl
run "check_input" {
  command = plan

  assert {
    condition     = terraform_data.local.input == 2
    error_message = "the expected local input is 2."
  }
}

run "reject_invalid_input" {
  command = plan

  variables {
    replicas = 0
  }

  expect_failures = [var.replicas]
}
```

## Нативные команды теста

Выполните во временном каталоге с обоими файлами.

```bash
terraform fmt -check
terraform init -backend=false -input=false
terraform validate
terraform test
```

## Источники

- [HashiCorp: Terraform tests](https://developer.hashicorp.com/terraform/language/tests)
- [HashiCorp: terraform_data](https://developer.hashicorp.com/terraform/language/resources/terraform-data)
- [HashiCorp: Validate](https://developer.hashicorp.com/terraform/cli/commands/validate)
