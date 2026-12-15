---
name: rbx-animation-reference-workflow
description: Use before creating, generating, or revising any Roblox animation (locomotion, idle, emote, interaction, cutscene, or combat) to pick a motion-capture or keyframe sprite-sheet reference and share frame-by-frame visual previews in chat.
---

# Roblox Animation Reference Workflow

## Overview
Never author a Roblox animation blindly or ask the user to inspect timing only inside Playtest (Playtest cannot pause or step through individual keyframes). Establish a **frame-by-frame visual reference** first and send it directly in chat.

## 1. Choose Your Reference Path

| Path | Best For | How to Acquire |
| :--- | :--- | :--- |
| **Path 1: Motion Capture / Real Ref** | Realistic R15 walk/run, emotes, complex body mechanics | Search web for motion-capture / animation reference sheets, or use Roblox `generate_animation` + local `Keyframe.Time` retiming. |
| **Path 2: Keyframe Sprite Sheet** | Stylized R6/R15 actions, dashes, swings, interactions, custom poses | Generate a clean **4–8 panel numbered Keyframe Sprite Sheet** (e.g. `1: Anticipation`, `2: Contact/Strike`, `3: Overshoot`, `4: Recovery`) on a neutral background. |

## 2. Host-Capability Gate (Important)

- **Antigravity / Codex / Claude Code (Image-Capable)**:
  1. Generate or fetch the sprite sheet / motion reference.
  2. **Display the reference image directly in chat** (markdown image or artifact) alongside the frame timestamps (`0.00s`, `0.08s`, `0.14s`...) so the user can review every pose before or alongside the real `ServerStorage.RADK_Animations` `KeyframeSequence` (with **no Luau code blocks dumped in chat**).
- **OpenCode / CLI-Only Hosts (No Built-In Image Gen)**:
  - **Do NOT** attempt to call image-generation tools or fail/loop on missing image tools.
  - Fall back cleanly to a **Keyframe Pose & Timing Table** in chat (`Frame # | Time (s) | Easing | Torso/COM | Limbs | Notes`), or optionally render a local Blender contact sheet and view it via `radk_viewer.web_fallback`.
