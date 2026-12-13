---
name: linux-ebpf-troubleshooting
description: "Diagnose Linux workload contention with PSI, scoped read-only metrics, and approved eBPF observability."
category: devops
tags: [linux, ebpf, troubleshooting, sre, kubernetes, chaos-engineering, networking]
models: [sonnet, opus, gpt-6, gemini-3, glm-5]
version: 1.1.0
created: 2026-10-28
updated: 2026-12-13
author: ssrjkk
---
# Linux and eBPF troubleshooting

## When to Use

Diagnose resource contention using read-only and scoped observations. Prefer basic host metrics before attaching probes.

## Dependencies

```bash
python --version
```

## Quick Start

Save as `demo.py`; run `python demo.py`. The input mimics Linux PSI and uses no kernel privileges.

```python
def average_stall(lines: str) -> dict[str, float]:
    result = {}
    for line in lines.splitlines():
        kind, *fields = line.split()
        data = dict(item.split("=", 1) for item in fields)
        result[kind] = float(data["avg10"])
    return result

sample = ("some avg10=1.25 avg60=0.48 avg300=0.09 total=10000\n"
          "full avg10=0.25 avg60=0.09 avg300=0.02 total=1200")
assert average_stall(sample) == {"some": 1.25, "full": 0.25}
print("Linux PSI fixture interpreted")
```

## Examples

```text
Read-only context: same time window, workload and cgroup; compare application latency with system pressure.
PSI some: at least one task stalled. Full: all non-idle tasks stalled for that resource.
```

## Step-by-Step

1. Align the symptom window and footprint. Compare application rates/errors/duration with system utilization, saturation and errors.
2. Check PSI for CPU, memory or I/O alongside existing metrics. System-wide CPU full is undefined, and Linux reports zero for compatibility on newer kernels; check the scope before interpreting it.
3. A high load average does not by itself prove CPU saturation. Use measurements and sample stacks only with approved tools and scope.
4. Attach observability probes only with least privileges, a bounded time window and a documented stop condition. Check overhead and data sensitivity before using them in production.

## Validation

Fixture checks numeric avg10 for some/full. It does not measure a live kernel, prove root cause, load eBPF, generate incidents, or modify descriptors.

## Troubleshooting

If disk is full and unlinked files are suspected, correlate open-file metadata with ownership and documented log reopen/restart procedure. Do not truncate arbitrary process file descriptors.

## Primary Sources

- [Linux kernel Pressure Stall Information](https://docs.kernel.org/accounting/psi.html)
- [bpftrace language and probe guides](https://bpftrace.org/docs/latest)
