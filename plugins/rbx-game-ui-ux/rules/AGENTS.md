# Roblox Game UI & UX Rules

- **Local Theme Reference First (No Web Search Detour)**: Before designing or restyling any Roblox UI, check `References/INDEX.md` inside this plugin, pick the matching theme folder (`01`..`07`), read its `THEME.md`, and inspect `blueprint_tokens.png` + `ref_01.png`..`ref_04.png` via `read_file`.
- **Responsive `1920x1080` + `UIScale`**: Design `ScreenGui` HUDs at `1920x1080` with `IgnoreGuiInset = true`, `ResetOnSpawn = false`, and an adaptive root `UIScale` (keeping interactive touch targets `>= 44x44 px`).
- **Use `UserInputService.PreferredInput`**: Switch keybind/gamepad/touch prompts via `UserInputService.PreferredInput` (`KeyboardAndMouse`, `Gamepad`, `Touch`) and `GetStringForKeyCode`/`GetImageForKeyCode`. Never guess device type from `TouchEnabled`.
- **Never Tween `Size` Inside `UIListLayout`/`UIGridLayout`**: Animate a child `UIScale` inside an inner `Content` container so sibling slots never jitter or reflow.
- **3D `BillboardGui` Safety**: Always set `AlwaysOnTop = false`, use Studs sizing (`UDim2.fromScale`), and set a reasonable `MaxDistance` (never pixel `Offset`).
- **Clean Global English UI**: Keep all player-facing UI text in English, and do not add `CostBadge` labels beneath skill icon slots unless explicitly requested.
