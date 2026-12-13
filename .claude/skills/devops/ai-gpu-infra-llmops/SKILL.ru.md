---
name: ai-gpu-infra-llmops
description: "Deploys and scales production AI/LLM and GPU infrastructure in Kubernetes using NVIDIA GPU Operator, DRA/MIG, vLLM tensor parallelism, KEDA scale-to-zero, Karpenter GPU nodes, Envoy AI Gateway, and LiteLLM. Use for self-hosted LLM serving and token cost governance."
category: devops
tags: [ai-infra, llmops, gpu, vllm, kubernetes, litellm, keda, karpenter]
models: [sonnet, opus, gpt-6, gemini-3, glm-5]
version: 1.0.0
created: 2026-10-28
updated: 2026-10-28
language: ru
original: ai-gpu-infra-llmops
author: ssrjkk
---
# GPU-инфраструктура для LLMOps

> Планируйте GPU-ёмкость и измеряйте поведение сервиса до оптимизации.

## Быстрый старт

Сохраните полный блок Python ниже как `demo.py` и запустите. Пример использует только синтетические данные.

```bash
python3 -I -S demo.py
```

## Когда использовать

- Используйте для сервинга, где память, топология и доступность GPU отличаются от CPU.
- Не стройте GPU-платформу, если API или CPU-инференс удовлетворяют требованиям приватности, задержки и бюджета.

## Практики

- Расширенные GPU-ресурсы предоставляет device plugin; GPU limit может определять request, либо оба значения должны совпадать.
- /dev/shm в оперативной памяти не является VRAM. Его размер зависит от задачи; лимит памяти Pod всё ещё важен.
- Не переносите настройки GPU-памяти, prefix cache и обещания задержки semantic cache как готовый рецепт; измеряйте на реальных длинах, конкуренции и требованиях изоляции.

## Зависимости

Python 3.11+ и стандартная библиотека; пакеты, ключи и сеть не нужны.

## Примеры

```python
GPU = "nvidia.com/gpu"

def gpu_count(resources: dict[str, dict[str, int]]) -> int:
    limits = resources.get("limits", {})
    requests = resources.get("requests", {})
    if GPU not in limits:
        if GPU in requests:
            raise ValueError("GPU request requires a matching limit")
        return 0
    limit = limits[GPU]
    if type(limit) is not int or limit < 1:
        raise ValueError("demo expects a positive integer count")
    if GPU in requests and (type(requests[GPU]) is not int or requests[GPU] != limit):
        raise ValueError("GPU request must match limit")
    return limit

def candidates(count: int, free_by_node: dict[str, int]) -> list[str]:
    return [name for name, free in sorted(free_by_node.items()) if free >= count]

want = gpu_count({"limits": {GPU: 2}})
assert candidates(want, {"node-a": 1, "node-b": 1}) == []
assert candidates(want, {"node-a": 1, "node-b": 2}) == ["node-b"]
for bad in ({"requests": {GPU: 1}}, {"requests": {GPU: 1}, "limits": {GPU: 2}}):
    try:
        gpu_count(bad)
    except ValueError:
        pass
    else:
        raise AssertionError("invalid GPU request/limit admitted")
print("GPU scheduling precheck: PASS")
```

## Пошагово

1. Проверьте доступный расширенный ресурс узла и физическую топологию.
2. Задайте ресурс для нагрузки, сверив версии образа, драйвера и модели.
3. Начните с одной зафиксированной модели и движка; включите холодный старт в небольшой нагрузочный тест.
4. Запишите время до первого токена, скорость выдачи и p95 под нагрузкой, отдельно стоимость и загрузку.

## Проверка

- Пример оценивает один Pod на одном узле по свободным GPU и проверяет простое соотношение request/limit.
- Это не симуляция Kubernetes, выделения устройств, пропускной способности, MIG, VRAM или производительности.

## Диагностика

- Для Pod в Pending начните с событий планировщика и доступных ресурсов: два GPU на разных узлах не удовлетворяют запрос одного Pod на два GPU.

## Нативный фрагмент контейнера Pod

Включайте фрагмент в спецификацию контейнера только после выбора настроек движка и проверки доступных ресурсов узлов. Он ничего не развёртывает сам.

```yaml
resources:
  limits:
    nvidia.com/gpu: 2
```

## Источники

- [Kubernetes: Schedule GPUs](https://kubernetes.io/docs/tasks/manage-gpus/scheduling-gpus/)
- [Kubernetes: Volumes and emptyDir](https://kubernetes.io/docs/concepts/storage/volumes/#emptydir)
