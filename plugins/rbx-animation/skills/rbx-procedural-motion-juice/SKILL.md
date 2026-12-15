---
name: rbx-procedural-motion-juice
description: Use when implementing Roblox procedural character motion, directional dash leaning, sprint banking, breathing/head-look, limb or weapon lag, recoil, hitstop, camera shake, FOV punch, or layering runtime CFrame offsets onto R6 Motor6D or R15 AnimationConstraint rigs.
---

# Roblox Procedural Motion & Juice

## Overview
Runtime procedural motion layers **analytical spring physics** on top of active animations (locomotion, idles, dashes, combat) without fighting Roblox's `Animator`, `NetworkOwnership`, or R15's `AnimationConstraint` upgrade.

## 1. Joint-Safe Layering (`RunService.PreSimulation`)
- **Never** overwrite `Motor6D.C0`/`C1` or `HumanoidRootPart.CFrame` inside `RenderStepped` for body leaning.
- Multiply into `joint.Transform` inside `RunService.PreSimulation` (after `Animator` writes `Transform`, before physics), checking `not animator.EvaluationThrottled`.
- Support both `AnimationConstraint` (R15) and `Motor6D` (R6) via `IsA("AnimationConstraint") or IsA("Motor6D")`.

## 2. Analytical Spring Tuning

| Motion Use Case | Frequency (`f`) | Damping (`d`) | Notes |
| :--- | :--- | :--- | :--- |
| **Directional Dash Lean** | `8–10` | `0.50–0.60` | Fast snap with subtle overshoot settle |
| **Sprint / Strafe Banking** | `5–7` | `0.70–0.85` | Smooth lean into `VectorToObjectSpace(velocity)` |
| **Camera Recoil / Shake** | `12–16` | `0.40–0.50` | Crisp impact kick without nausea |

## 3. Impact & Motion Juice (Client)
1. **Track-Speed Hitstop**: Briefly call `track:AdjustSpeed(0.02)` for `0.04–0.08s`, then restore `1.0` — never freeze `RenderStepped` or the client thread.
2. **Directional Camera Kick + FOV Punch**: Apply spring-damped pitch/roll + temporary `+5° to +8°` FOV punch on dash/impact.
3. **Motion Trails**: Enable `Trail` attachments only between `HitStart` and `HitEnd` markers.

## 4. Complete Reference
See [references/procedural_motion.lua](references/procedural_motion.lua) for the analytical `Spring`, universal R6/R15 `PreSimulation` tilt controller, `Hitstop`, and `CameraJuice` module.
