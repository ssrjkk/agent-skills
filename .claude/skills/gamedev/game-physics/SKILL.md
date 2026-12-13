---
name: game-physics
description: "Use fixed-step simulation for puzzle games, platformers and other games where motion and collision should not depend on render cadence."
category: gamedev
tags: [physics, game-dev, rigid-body, collision, raycast, simulation, 2d, 3d]
models: [sonnet, opus, gpt-6, gemini-3, glm-5]
created: 2026-09-29
author: ssrjkk
version: 1.1.0
updated: 2026-12-13
---
# Game Physics

## Quick Start

The offline exercise models a puzzle token above an infinite floor. It needs Python 3.10+ and no game engine.

```bash
python3 examples/fixed_step.py
```

## When to Use

Use fixed-step simulation for puzzle games, platformers and other games where motion and collision should not depend on render cadence.

## Step-by-Step

1. Separate simulation state from rendering. Accumulate frame time, step by a fixed interval, and interpolate between completed simulation snapshots when rendering faster or slower.

2. Define a frame-stall policy: cap how many ticks a frame may process and decide whether excess game time is dropped or carried forward. The exercise rejects frames greater than 250 ms; production should handle them deliberately.

3. Use consistent units and engine transforms. Test contact separately from response; resting contacts may need tolerances or a solver to avoid visible jitter.

4. Profile broad-phase candidates, contact counts and step duration in the actual scene. Use the engine's swept/continuous collision mode for relevant small, fast shapes that could skip thin barriers.

## Examples

- [fixed_step.py](./examples/fixed_step.py)

```python
from math import isclose

# Semi-implicit Euler: update velocity before position.
dt = 1.0 / 120
velocity = 0.0 - 9.81 * dt
height = 1.0 + velocity * dt
assert height < 1.0 and isclose(velocity, -0.08175)
```

## Validation

Two frame schedules covering two seconds must settle the token to exactly the same state. Test zero-step frames, bounce damping, no penetration and long-frame behavior alongside the main demonstration.

## Troubleshooting

This is not a rigid-body engine, 2D contact solver, or performance benchmark. A fixed step alone does not guarantee identical results across platforms or network peers.

## Sources

- [Box2D simulation and stepping](https://box2d.org/documentation/md_simulation.html)
