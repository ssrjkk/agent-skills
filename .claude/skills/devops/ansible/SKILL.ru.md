---
name: ansible
description: "Automate infrastructure with Ansible: playbooks, roles, inventory, modules, and idempotency. Use for config management and provisioning."
category: devops
tags: [ansible, devops, russian]
models: [sonnet, opus]
version: "1.0"
language: ru
original: ansible
author: ssrjkk
---
# Ansible

> Проверяйте локальную сходимость и границы режима check.

## Быстрый старт

Сохраните полный блок Python ниже как `demo.py` и запустите. Пример использует только синтетические данные.

```bash
python3 -I -S demo.py
```

## Когда использовать

- Используйте для повторяемой конфигурации с явным inventory и целевым состоянием.
- Начните с одного временного хоста или localhost до изменений во всём парке.

## Практики

- Используйте модули состояния вроде ansible.builtin.copy вместо shell, где возможно.
- Check — прогноз только для поддерживающих модулей; задача может его отключить. До запуска проверьте playbook и роли.
- Используйте --diff только для нечувствительных файлов. Сверяйте область хостов и права. Ansible Vault шифрует данные на диске, не в логах.

## Зависимости

Python 3.11+ и стандартная библиотека; пакеты, ключи и сеть не нужны.

## Примеры

```python
from pathlib import Path
from tempfile import TemporaryDirectory

def converge(path: Path, desired: bytes, *, check: bool = False) -> bool:
    current = path.read_bytes() if path.exists() else None
    changed = current != desired
    if changed and not check:
        path.write_bytes(desired)
    return changed

with TemporaryDirectory() as scratch:
    local = Path(scratch) / "demo-config.txt"
    example = b"mode=demo\n"
    assert converge(local, example, check=True)
    assert not local.exists()
    assert converge(local, example)
    assert not converge(local, example)
    local.write_bytes(b"mode=drift\n")
    assert converge(local, example, check=True)
    assert local.read_bytes() == b"mode=drift\n"
    assert converge(local, example)
    assert local.read_bytes() == example
print("local desired-state convergence: PASS")
```

## Пошагово

1. В пустом временном каталоге сохраните play.yml из примера и используйте явный localhost с локальным соединением.
2. Для реального контроллера закрепите версию ansible-core и выполните показанную последовательность проверки, применения и повтора.
3. Сравните recap двух применений: changed=1, затем changed=0 для этой отдельной задачи copy.
4. Перед массовым запуском проверьте pattern хостов, ограничьтесь canary и отдельно проверьте состояние приложения.

## Проверка

- Пример Python иллюстрирует локальное целевое состояние: check не пишет, повтор стабилен, дрейф исправляется.
- Пример не запускает CLI Ansible и не настраивает удалённые хосты.

## Диагностика

- Если второе применение снова меняет файлы, проверьте отметки времени, форматирование, недетерминированные шаблоны и changed_when.

## Нативный playbook для localhost

Сохраните как `play.yml` во временном каталоге. Playbook записывает учебный файл рядом с собой.

```yaml
- hosts: localhost
  gather_facts: false
  tasks:
    - name: Converge example configuration
      ansible.builtin.copy:
        dest: "{{ playbook_dir }}/demo-config.txt"
        content: "mode=demo\n"
        mode: "0600"
```

## Источники

- [Ansible: Validating tasks in check and diff mode](https://docs.ansible.com/projects/ansible/latest/playbook_guide/playbooks_checkmode.html)
- [Ansible: Built-in copy module](https://docs.ansible.com/projects/ansible/latest/collections/ansible/builtin/copy_module.html)

```bash
ansible-playbook -i localhost, -c local --syntax-check play.yml
ansible-playbook -i localhost, -c local --check --diff play.yml
ansible-playbook -i localhost, -c local play.yml
ansible-playbook -i localhost, -c local play.yml
```
