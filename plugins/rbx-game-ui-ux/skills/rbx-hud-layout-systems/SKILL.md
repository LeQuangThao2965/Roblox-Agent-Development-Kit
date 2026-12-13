---
name: rbx-hud-layout-systems
description: Use when designing, building, refactoring, or auditing Roblox ScreenGui HUDs, skill hotbars, health or ultimate bars, inventory or shop modals, cross-device mobile/PC/gamepad UI scaling, or 3D BillboardGui and SurfaceGui elements.
---

# Roblox HUD & Layout Systems

## Overview
Modern Roblox battlegrounds HUDs stay crisp from phones to 4K monitors by designing at `1920x1080`, scaling through a single root `UIScale`, and adapting prompts via `UserInputService.PreferredInput`.

## 0. Local Theme Reference First
Before building or restyling any UI, open `../../References/INDEX.md` (or `<repo>/plugins/rbx-game-ui-ux/References/INDEX.md` in Codex/OpenCode), select the matching theme folder (`01-battlegrounds-combat` .. `07-minimalist-modern-clean`), read `THEME.md`, and inspect `blueprint_tokens.png` + `ref_01.png`..`ref_04.png` with `read_file` instead of searching the web.

## 1. ScreenGui & Adaptive `UIScale`
- Set `IgnoreGuiInset = true` (respect `GuiService:GetGuiInset()` for top-bar clearance) and `ResetOnSpawn = false` on persistent HUDs.
- Attach a root `UIScale` updated on `ViewportSize` changes:
  `rootUIScale.Scale = math.clamp(math.min(vp.X / 1920, vp.Y / 1080), 0.55, 1.35)`

## 2. 60-30-10 Palette & `ZIndex` Bands
- **60% Base**: Dark translucent slate (`Color3.fromRGB(15, 23, 42)` at `0.15–0.30` transparency), never pure `#000000`.
- **30% Structure**: `UIStroke` (`1.5–2px`, subtle light slate/accent) + `UICorner` (`8–12px`).
- **10% Accent**: High-contrast CTA/ready-state glow (`Cyan`/`Amber`).
- **`ZIndex` Bands**: `1–5` static HUD, `6–10` interactive slots/bars, `11–20` `CanvasGroup` modals, `21+` hit markers & toasts.

## 3. Clean Skill-Slot Hierarchy
```text
SkillSlot (Frame, inside UIListLayout)
└── Content (Frame, AnchorPoint 0.5, 0.5, Size 1,0,1,0)
    ├── UIScale (animate Scale here, NEVER Slot.Size)
    ├── Icon (ImageLabel)
    ├── CooldownOverlay (Frame, AnchorPoint 0,1, Position 0,0,1,0)
    └── KeybindBadge (TextLabel, top-left/bottom-right)
```
*(Do not add `CostBadge` labels below skill icon slots unless requested.)*

## 4. Cross-Device `PreferredInput` & `BillboardGui`
- Branch prompts on `UserInputService.PreferredInput` (`KeyboardAndMouse`, `Gamepad`, `Touch`) and `GetPropertyChangedSignal("PreferredInput")` — never `TouchEnabled`.
- For 3D `BillboardGui`: `AlwaysOnTop = false`, `Size = UDim2.fromScale(studW, studH)`, and explicit `MaxDistance`.
