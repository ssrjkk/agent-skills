---
name: argocd
description: "Deploy applications on Kubernetes with Argo CD: GitOps, applications, sync policies, health checks, and rollbacks. Use for declarative deployments."
category: devops
tags: [argocd, devops, russian]
models: [sonnet, opus]
version: "1.0"
language: ru
original: argocd
author: ssrjkk
---
# Argo CD

> Управляйте синхронизацией осознанно и заранее проверяйте способ восстановления.

## Быстрый старт

Сохраните полный блок Python ниже как `demo.py` и запустите. Пример использует только синтетические данные.

```bash
python3 -I -S demo.py
```

## Когда использовать

- Используйте, если контроллер должен приводить Kubernetes к версионируемому состоянию.
- Начните с ручной синхронизации для критичных сервисов и сложных миграций.

## Практики

- Закрепляйте версию Argo CD и проверяйте установочные манифесты; не применяйте непроверенный плавающий URL stable.
- Автосинхронизация, удаление ресурсов и self-heal — отдельные решения; allowEmpty задавайте явно и осторожно.
- Ограничьте источники, пространства имён и типы ресурсов в AppProject; проверяйте список отрендеренных ресурсов перед prune.

## Зависимости

Python 3.11+ и стандартная библиотека; пакеты, ключи и сеть не нужны.

## Примеры

```python
def preview(
    desired: set[str], tracked_live: set[str], *, prune: bool = False,
    allow_empty: bool = False,
) -> dict[str, list[str]]:
    stale = tracked_live - desired
    if prune and stale and not desired and not allow_empty:
        raise ValueError("refusing an empty desired inventory")
    return {
        "add": sorted(desired - tracked_live),
        "stale": sorted(stale),
        "delete": sorted(stale) if prune else [],
    }

tracked = {"Deployment/web", "ConfigMap/old"}
want = {"Deployment/web", "Service/web"}
assert preview(want, tracked) == {
    "add": ["Service/web"], "stale": ["ConfigMap/old"], "delete": [],
}
assert preview(want, tracked, prune=True)["delete"] == ["ConfigMap/old"]
assert preview(set(), tracked)["delete"] == []
try:
    preview(set(), tracked, prune=True)
except ValueError:
    pass
else:
    raise AssertionError("dangerous empty desired state was accepted")
print("GitOps inventory preview: PASS")
```

## Пошагово

1. Зарегистрируйте ограниченный проект и пространство имён; для репетиции закрепите проверенную ревизию.
2. Сравните желаемые и фактические ресурсы: добавления, изменения, удаления. Начните с ручной синхронизации.
3. Не путайте Synced и Healthy; проверьте нагрузку и зависимости после применения.
4. При автосинхронизации используйте проверенный revert в Git: Argo CD rollback недоступен, пока автоматическая синхронизация включена.

## Проверка

- Пример только сравнивает ID отслеживаемых ресурсов: удаление выключено, prune требует явного решения, пустое состояние защищено.
- Пример не реализует контроллер Argo, владение ресурсами, порядок waves, каскадное удаление или проверку здоровья.

## Диагностика

- Если ручная правка неожиданно исчезает, проверьте self-heal, Git-источник и события контроллера вместо повторной правки ресурса.

## Нативная sync policy для Application

Частичная спецификация Application оставляет автосинхронизацию выключенной в поддерживающих поле версиях Argo CD. Включайте автоматический режим только после ревью prune и self-heal.

```yaml
spec:
  syncPolicy:
    automated:
      enabled: false
      prune: false
      selfHeal: false
      allowEmpty: false
```

## Источники

- [Argo CD: Automated sync policy](https://argo-cd.readthedocs.io/en/stable/user-guide/auto_sync/)
- [Argo CD: Projects](https://argo-cd.readthedocs.io/en/stable/user-guide/projects/)
