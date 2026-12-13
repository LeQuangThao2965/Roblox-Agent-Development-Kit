---
name: rbx-ui-motion-feedback
description: Use when animating Roblox GuiObjects, button hover and press squish, skill slot cooldown sweeps, damage health-bar ghost trails, ultimate meter fills, modal popups, or notification toasts that feel static, sluggish, or unresponsive.
---

# Roblox UI Motion & Tactile Feedback

## Overview
Tactile UI feels responsive when hover/press feedback animates **child `UIScale`** (zero layout reflow), cooldowns sync to **server time**, and modals fade cleanly via **`CanvasGroup.GroupTransparency`**.

## 1. Button Hover & Press Squish (Layout-Safe)
- **Never** tween `GuiButton.Size` inside `UIListLayout` or `UIGridLayout`.
- Place a `UIScale` inside an inner `Content` container and tween `uiScale.Scale`:
  - Hover: `1.08` (`0.12s`, `Enum.EasingStyle.Back`, `Out`)
  - Press: `0.92` (`0.06s`, `Enum.EasingStyle.Quad`, `Out`)
  - Release/Leave: `1.00` (`0.12s`, `Enum.EasingStyle.Back`, `Out`)

## 2. Server-Time Cooldown Sweep + Ready Pulse
- Drive cooldowns from `workspace:GetServerTimeNow()` (never `task.wait(duration)` blocking).
- Scale `CooldownOverlay.Size` (`UDim2.fromScale(1, remaining / duration)`) from bottom-anchored `AnchorPoint = Vector2.new(0, 1)`.
- On completion (`remaining <= 0`), pulse `UIScale` to `1.14 -> 1.0` so the player immediately feels the skill is ready.

## 3. Dual-Layer Ghost Damage Bar & `CanvasGroup` Modals
- **Health/Ult Bar**: Tween `PrimaryFill` fast (`0.08s`, `Quad Out`), hold `GhostTrail` for `0.25s`, then tween `GhostTrail` (`0.35s`, `Cubic Out`).
- **Modals**: Wrap the modal in `CanvasGroup` and tween `GroupTransparency` (`1 -> 0`) + `UIScale` (`0.92 -> 1.0`) together.
- **Complete Reference**: See [references/ui_spring_feedback.lua](references/ui_spring_feedback.lua) for the full Luau module.
