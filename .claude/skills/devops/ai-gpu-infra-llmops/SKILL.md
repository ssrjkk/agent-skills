---
name: ai-gpu-infra-llmops
description: "Deploys and scales production AI/LLM and GPU infrastructure in Kubernetes using NVIDIA GPU Operator, DRA/MIG, vLLM tensor parallelism, KEDA scale-to-zero, Karpenter GPU nodes, Envoy AI Gateway, and LiteLLM. Use for self-hosted LLM serving and token cost governance."
category: devops
tags: [ai-infra, llmops, gpu, vllm, kubernetes, litellm, keda, karpenter]
models: [sonnet, opus, gpt-6, gemini-3, glm-5]
version: 1.0.0
created: 2026-10-28
updated: 2026-10-28
author: ssrjkk
---
# GPU Infrastructure for LLMOps

> Schedule inference capacity and measure actual service behavior before optimizing it.

## Quick Start

Save the complete Python block below as `demo.py` and run it. The fixture uses only synthetic data.

```bash
python3 -I -S demo.py
```

## When to Use

- Use for GPU-serving workloads whose memory, topology or availability differ from CPU applications.
- Skip a GPU platform when a managed API or CPU inference meets privacy, latency and budget needs.

## Best Practices

- Kubernetes extended GPU resources come from a device plugin; a GPU limit can imply the request, or request and limit may both be set to the same quantity.
- A memory-backed /dev/shm is not VRAM and its size is workload-specific. A pod memory limit still matters.
- Do not copy GPU-memory-utilization, prefix caching or semantic-cache latency promises. Benchmark with representative input/output lengths, concurrency and isolation requirements.

## Dependencies

Python 3.11+ and its standard library; no downloads, credentials, or network.

## Examples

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

## Step-by-Step

1. Check the node's allocatable extended resource and actual topology.
2. Declare the resource for the workload and verify image, driver and model versions together.
3. Start with one pinned model/engine and a small load test including a cold start.
4. Record time to first token, output tokens per second and p95 latency under load; keep cost and utilization per workload.

## Validation

- The preview calculates per-Pod admission against a single node's free GPU counts and models the simple request/limit relation.
- It does not simulate Kubernetes, actual device allocation, fabric bandwidth, MIG scheduling, VRAM or throughput.

## Troubleshooting

- For a Pending pod, start with its scheduler events and allocatable quantities; two GPUs on different nodes cannot satisfy a single pod requesting two GPUs.

## Native Pod container fragment

Merge the fragment into a container specification only after deciding the engine's runtime configuration and observing allocatable resources. It does not deploy anything.

```yaml
resources:
  limits:
    nvidia.com/gpu: 2
```

## Resources

- [Kubernetes: Schedule GPUs](https://kubernetes.io/docs/tasks/manage-gpus/scheduling-gpus/)
- [Kubernetes: Volumes and emptyDir](https://kubernetes.io/docs/concepts/storage/volumes/#emptydir)
