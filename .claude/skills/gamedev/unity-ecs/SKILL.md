---
name: unity-ecs
description: "Use Unity Entities when profiling shows a repeated data-driven workload where a compact component layout and batch processing are useful."
category: gamedev
tags: [unity, ecs, dots, jobs, burst, game-dev, performance, csharp]
models: [sonnet, opus, gpt-6, gemini-3, glm-5]
created: 2026-09-29
author: ssrjkk
version: 1.1.0
updated: 2026-12-13
---
# Unity ECS

## Quick Start

Use a Unity version supported by the Entities 1.4 package. The bundled editor exercise bakes a data component on an empty GameObject inside a SubScene and updates its entity's local X coordinate.

```bash
# Copy this file into an existing Unity project with Entities 1.4.
# Run from the project root; the source file must retain its name.
mkdir -p Assets/SkillExamples
cp /path/to/DriftExercise.cs Assets/SkillExamples/
```

## When to Use

Use Unity Entities when profiling shows a repeated data-driven workload where a compact component layout and batch processing are useful.

## Step-by-Step

1. Install Entities in Package Manager and keep package resolution locked in your project. Create and save a SubScene, add an empty object to it, and attach DriftExercise. Leave the field at 2 m/s.

2. Request Dynamic transform usage in the baker and write LocalTransform in the main-thread system. For parented entities, this is local motion, not movement along global X.

3. Use RefRO for data you only read and RefRW for mutations; walk only the component set you need. The simple query synchronizes relevant dependencies; profile before moving it to IJobEntity.

4. When adding jobs, preserve dependencies and use command buffers for structural changes at a clear playback boundary. Adding/removing components inside the query loop can invalidate iteration.

## Examples

- [DriftExercise.cs](./examples/DriftExercise.cs)

```csharp
// ISystem.OnUpdate: read velocity and update the local transform.
foreach (var (transform, rate) in SystemAPI.Query<RefRW<LocalTransform>, RefRO<DriftRate>>())
{
    float3 pos = transform.ValueRO.Position;
    pos.x += rate.ValueRO.MetresPerSecond * SystemAPI.Time.DeltaTime;
    transform.ValueRW.Position = pos;
}
```

## Validation

Enter Play mode and inspect the baked entity in Entities Hierarchy/Inspector in the active World. Compare its X position over game time: at 2 m/s, half a simulation second adds about one unit. Change the field to zero and check that it stops after rebake/restart.

## Troubleshooting

Source and package APIs were reviewed; Unity Editor, baking, Burst and profiler were not run here. If nothing moves, check the active World, SubScene load state and presence of both components before tuning performance.

## Sources

- [Unity Entities 1.4](https://docs.unity3d.com/Packages/com.unity.entities@1.4/manual/index.html)
- [SystemAPI.Query](https://docs.unity3d.com/Packages/com.unity.entities@1.4/manual/systems-systemapi-query.html)
- [Baker overview](https://docs.unity3d.com/Packages/com.unity.entities@1.4/manual/baking-baker-overview.html)
