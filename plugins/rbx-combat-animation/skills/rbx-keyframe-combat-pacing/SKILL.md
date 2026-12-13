---
name: rbx-keyframe-combat-pacing
description: Use when creating, scripting, generating, or fixing Roblox character animations, KeyframeSequences, M1 combos, dashes, heavy attacks, or skill movesets that feel stiff, robotic, floaty, or lack battlegrounds impact.
---

# Roblox Keyframe Combat Pacing

## Overview
Battlegrounds animations (*The Strongest Battlegrounds*, *Jujutsu Shenanigans*) feel snappy because they use **extreme speed contrast**, **deliberate R6 translation-offset smears** (or R15 whip-chain lag), and **overshoot-and-settle** curves rather than uniform `Linear` interpolation.

## 1. Lock Rig Style First

| Rig | Visual Style | Translation Offset (`Pose.CFrame.Position`) | Limb Chain Behavior |
| :--- | :--- | :--- | :--- |
| **R6** | Cartoonish / Battlegrounds snap | **Allowed (`0.35–0.85` studs)** on limbs/torso during 1–3 frame strikes for "floating/smear" reach | `Torso` leads; `Head` & off-arm lag `1–3` frames |
| **R15** | Cinematic / Articulated | **Subtle (`<= 0.08` studs)** on `LowerTorso`/`UpperTorso` only; keep joints connected | Stagger `UpperTorso -> UpperArm -> LowerArm -> Hand` by `0.02–0.04s` |

## 2. Asymmetric 4-Phase Frame Budget (60 fps)
Never space keyframes evenly. Use `Enum.PoseEasingStyle.CubicV2` (never `Linear` for main strikes, and never deprecated `Cubic`).

| Phase | Duration | Easing (`PoseEasingStyle` / `Direction`) | Goal |
| :--- | :--- | :--- | :--- |
| **1. Anticipation** | `0.12–0.22s` (`7–13` frames) | `CubicV2` / `In` | Compress COM (`-0.3` to `-0.5` Y), coil torso opposite to strike |
| **2. Strike / Smear** | `0.02–0.05s` (`1–3` frames) | `CubicV2` / `Out` (or `Constant` for flash-step) | Snap limb + torso forward **10–18% past target** (overshoot) + R6 translation offset |
| **3. Impact Settle** | `0.05–0.09s` (`3–5` frames) | `CubicV2` / `Out` | Pull back slightly to true contact pose; fire `KeyframeMarker` (`HitFrame`) |
| **4. Recovery** | `0.18–0.30s` (`11–18` frames) | `CubicV2` / `InOut` | Return to idle with `2–4` frame head/arm overlapping lag |

## 3. Signature Battlegrounds Dash Pose
For a snappy directional dash:
- **Torso / Root**: Pitch forward `28°–42°`, roll/yaw into dash vector, drop COM `-0.45` studs Y.
- **Guard Arm(s)**: Raise across chest (`~80°–95°` pitch/roll) with `+0.25` stud forward/inward R6 offset.
- **Legs**: Tuck lead knee (`+0.35` Y, `+0.4` forward), sweep trailing leg back (`-35°`).

## 4. Authoring Path & Safe One-Shot Playback
- **Use `generate_animation`** for R15 locomotion/emotes, then retime `Keyframe.Time` locally for snappier pacing.
- **Use programmatic `KeyframeSequence` / Moon Animator / Blender** for R6 battlegrounds combat, custom `KeyframeMarker` hit windows, and R6 smear offsets.
- **Playback Contract**: Always set `track.Looped = false` before `track:Play()`, use `Enum.AnimationPriority.Action`–`Action4`, and bind a hard timeout `track:Stop(fadeTime)` so tracks never stick.
- **Complete Reference**: See [references/keyframe_recipes.lua](references/keyframe_recipes.lua) for a runnable R6/R15 Directional Dash builder and safe one-shot player.
