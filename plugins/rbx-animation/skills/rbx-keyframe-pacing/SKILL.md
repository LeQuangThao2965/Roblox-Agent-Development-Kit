---
name: rbx-keyframe-pacing
description: Use when authoring, retiming, or fixing Roblox KeyframeSequences for idles, walk/run cycles, emotes, interactions, tools, cutscenes, dashes, or combat attacks that feel stiff, robotic, floaty, or unevenly paced.
---

# Roblox Keyframe Pacing

## Overview
Expressive Roblox animations (from subtle idles and walk cycles to snappy battlegrounds moves) rely on **clear silhouettes**, **weight shift**, **overlapping action**, and **`Enum.PoseEasingStyle.CubicV2`** (never deprecated `Cubic` or uniform `Linear` for main beats).

## 1. Lock Rig Style First

| Rig | Visual Style | Translation Offset (`Pose.CFrame.Position`) | Limb Chain Behavior |
| :--- | :--- | :--- | :--- |
| **R6** | Cartoonish / Stylized snap | **Allowed (`0.35–0.85` studs)** on limbs/torso during fast 1–3 frame accents | `Torso` leads; `Head` & off-arm lag `1–3` frames |
| **R15** | Cinematic / Articulated | **Subtle (`<= 0.08` studs)** on `LowerTorso`/`UpperTorso` only; keep joints connected | Stagger `UpperTorso -> UpperArm -> LowerArm -> Hand` by `0.02–0.04s` |

## 2. Pacing Patterns by Animation Type

- **Looped Cycles (Idle, Walk, Run, Swim)**:
  - Key **Contact -> Down -> Passing -> High-Point** poses with `CubicV2` `InOut`, opposite arm/leg counter-rotation, and subtle `0.05–0.15` stud vertical COM bob. Set `track.Looped = true`.
- **One-Shot Actions (Emotes, Interactions, Dashes, Attacks)**:
  - Use **Asymmetric 4-Phase Pacing** (`60 fps`):
    1. **Anticipation** (`0.12–0.22s`, `CubicV2 In`): Compress COM, coil opposite to action.
    2. **Peak / Snap** (`0.02–0.05s`, `CubicV2 Out` or `Constant`): Push **10–18% past target** (overshoot) + R6 smear offset if stylized.
    3. **Impact Settle** (`0.05–0.09s`, `CubicV2 Out`): Settle to true contact pose; fire `KeyframeMarker`.
    4. **Overlapping Recovery** (`0.18–0.30s`, `CubicV2 InOut`): Return to idle with `2–4` frame head/arm lag.
  - Always set `track.Looped = false` before `track:Play()`, use `Enum.AnimationPriority.Action`–`Action4`, and bind a timeout `track:Stop(fadeTime)`.

## 3. Build & Save Real `KeyframeSequence` in Studio (`ServerStorage`)
1. Call `list_roblox_studios` and verify the target place (`PlaceId == 0` sandbox, or user-confirmed target place).
2. Run `execute_luau` (`datamodel_type="Edit"`) to build the `KeyframeSequence` with nested `Pose` hierarchy (`HumanoidRootPart -> Torso/LowerTorso -> ...`), `Enum.PoseEasingStyle.CubicV2`, and `KeyframeMarker`s, parented to `ServerStorage.RADK_Animations.<AnimName>`, ending with `ChangeHistoryService:SetWaypoint(...)`.
3. Return compact verification JSON (`path`, `rigType`, `duration`, `keyframeCount`, `loop`, `priority`) and report the visual reference + `ServerStorage` path in chat **without dumping Luau code blocks into chat**.

## 4. Complete Reference
See [references/keyframe_recipes.lua](references/keyframe_recipes.lua) for a runnable `KeyframeSequence` builder and safe one-shot player.
