---
name: k8s-baremetal-multicluster
description: "Plan bare-metal and multi-cluster Kubernetes address space, Service IP allocation, routing, and migration checks."
category: devops
tags: [kubernetes, bare-metal, talos, cilium, bgp, kubebuilder, backstage, vcluster]
models: [sonnet, opus, gpt-6, gemini-3, glm-5]
version: 1.1.0
created: 2026-10-28
updated: 2026-12-13
author: ssrjkk
---
# Bare-metal Kubernetes and multi-cluster planning

## When to Use

Design cluster boundaries and address space before applying any platform configuration. This example is an offline allocation check.

## Dependencies

```bash
python --version
```

## Quick Start

Save as `demo.py`; run `python demo.py`. CIDR input is strict, so accidental host bits are rejected rather than silently normalized.

```python
from ipaddress import ip_network
from itertools import combinations

def overlapping_pool_names(pools: dict[str, str]) -> list[tuple[str, str]]:
    networks = [(name, ip_network(cidr, strict=True)) for name, cidr in pools.items()]
    return [
        (left_name, right_name)
        for (left_name, left), (right_name, right) in combinations(networks, 2)
        if left.version == right.version and left.overlaps(right)
    ]

assert overlapping_pool_names({"west": "10.40.0.0/16", "east": "10.41.0.0/16"}) == []
assert overlapping_pool_names({"west": "10.40.0.0/16", "new": "10.40.8.0/24"}) == [("west", "new")]
print("CIDR allocation plan OK")
```

## Examples

```text
Plan record: cluster, Pod/Service networks, VIP ownership, peer policy, storage topology, rollback owner.
```

## Step-by-Step

1. Inventory routed ranges, management interfaces, and existing Pod/Service networks. Apply your CNI's documented uniqueness rules, and reserve separate ranges where they actually share routing.
2. Choose the Service IP allocation and announcement components independently. An allocated VIP is not evidence of advertisement or route acceptance.
3. If replacing kube-proxy, follow the release-specific Talos/Cilium bootstrap guide for API reachability; do not remove a working service dataplane as a generic first step.
4. Validate route acceptance, endpoint state and failover independently in staging before migration. Treat storage choice as a workload/recovery decision; local disks create node affinity.

## Validation

Local fixture covers disjoint ranges and a subnet overlap. It does not verify Cilium/Talos, BGP peering, failover, provisioning speed, or storage.

## Troubleshooting

VIP assigned but unreachable: compare allocator status, router route acceptance, and endpoint readiness before changing configuration. Preserve an out-of-band management and rollback path.

## Primary Sources

- [Cilium Cluster Mesh prerequisites](https://docs.cilium.io/en/stable/network/clustermesh/clustermesh/)
- [Cilium BGP Control Plane](https://docs.cilium.io/en/stable/network/bgp-control-plane/bgp-control-plane/)
- [Talos Cilium setup](https://www.talos.dev/latest/kubernetes-guides/network/deploying-cilium/)
