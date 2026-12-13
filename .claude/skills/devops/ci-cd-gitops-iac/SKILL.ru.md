---
name: ci-cd-gitops-iac
description: "Builds secure CI/CD pipelines (GitHub Actions, GitLab CI, Dagger Go SDK, rootless BuildKit/Kaniko), OIDC tokenless cloud auth, OpenTofu/Terraform with Terragrunt, Supply Chain security (SBOM, Cosign, Kyverno), and ArgoCD GitOps with Canary rollouts. Use for end-to-end delivery automation."
category: devops
tags: [ci-cd, gitops, argocd, opentofu, terraform, dagger, oidc, devsecops]
models: [sonnet, opus, gpt-6, gemini-3, glm-5]
version: 1.0.0
created: 2026-10-28
updated: 2026-10-28
language: ru
original: ci-cd-gitops-iac
author: ssrjkk
---
# CI/CD, GitOps и IaC

> Разделяйте проверку, ревью инфраструктурных изменений и продвижение по средам.

## Быстрый старт

Сохраните полный блок Python ниже как `demo.py` и запустите. Пример использует только синтетические данные.

```bash
python3 -I -S demo.py
```

## Когда использовать

- Используйте для сборки неизменяемых артефактов и контролируемых инфраструктурных изменений.
- Не запускайте инфраструктурный apply на каждый pull request.

## Практики

- Для Terraform инициализируйте валидацию без backend в чистом окружении. План по реальному состоянию — отдельная операция с ограниченными правами.
- Разделяйте непривилегированную сборку и защищённое продвижение; закрепляйте сторонние actions полным commit SHA, а образы — digest.
- Сохранённый план и state могут содержать приватные значения. Ограничьте доступ и срок хранения; не публикуйте исходный план, JSON или state в логах.

## Зависимости

Python 3.11+ и стандартная библиотека; пакеты, ключи и сеть не нужны.

## Примеры

```python
import json

KNOWN = {
    ("no-op",), ("create",), ("read",), ("update",), ("delete",),
    ("delete", "create"), ("create", "delete"),
}

def deletions(raw: str) -> list[str]:
    plan = json.loads(raw)
    if not isinstance(plan, dict) or not isinstance(plan.get("resource_changes"), list):
        raise ValueError("explicit resource_changes list required")
    flagged = set()
    for item in plan["resource_changes"]:
        if not isinstance(item, dict) or not isinstance(item.get("address"), str):
            raise ValueError("invalid resource address")
        change = item.get("change")
        actions = change.get("actions") if isinstance(change, dict) else None
        if not isinstance(actions, list) or not all(isinstance(a, str) for a in actions):
            raise ValueError("invalid action sequence")
        if tuple(actions) not in KNOWN:
            raise ValueError("unrecognized action sequence; require manual review")
        if "delete" in actions:
            flagged.add(item["address"])
    return sorted(flagged)

def fixture(*actions: list[str]) -> str:
    return json.dumps({"resource_changes": [
        {"address": f"demo.{i}", "change": {"actions": a}} for i, a in enumerate(actions)
    ]})

assert deletions(fixture(["create"], ["update"])) == []
assert deletions(fixture(["read"], ["delete", "create"], ["create", "delete"], ["delete"])) == [
    "demo.1", "demo.2", "demo.3",
]
for bad in ("{}", fixture(["unrecognized"])):
    try:
        deletions(bad)
    except ValueError:
        pass
    else:
        raise AssertionError("unknown plan shape was accepted")
print("Terraform plan removal precheck: PASS")
```

## Пошагово

1. Запустите форматирование, init без backend и validate, закрепив CLI и добавив lockfile зависимостей, где применимо.
2. Стройте план в защищённой среде с нужным workspace и state. Требуйте ревью для любого delete, включая замены.
3. Привязывайте подтверждение к конкретному плану, workspace и коммиту. Применяйте только одобренный план; при дрейфе пересоберите его.
4. Продвигайте проверенный digest образа через GitOps-источник и проверьте здоровье после синхронизации.

## Проверка

- Пример проверяет массивы действий синтетического Terraform JSON и обе последовательности замены; незнакомая форма не получает пропуск.
- Это не полноценный policy engine: он не оценивает безопасность create/update, полноту реального плана или подлинность подтверждения.

## Диагностика

- Если продвижение отличается от проверенного плана, сверьте коммит, lockfile, workspace и сам артефакт; отправьте новый план на ревью.

## Нативное форматирование и валидация

Запускайте только проверенный код в чистой задаче валидации. Init может загружать модули и провайдеры, но не должен читать backend реальной среды.

```bash
terraform fmt -check -recursive
terraform init -backend=false -input=false
terraform validate
```

## Источники

- [HashiCorp: Plan command](https://developer.hashicorp.com/terraform/cli/commands/plan)
- [HashiCorp: JSON output format](https://developer.hashicorp.com/terraform/internals/json-format)
- [GitHub: Secure use of GitHub Actions](https://docs.github.com/en/actions/reference/security/secure-use)
