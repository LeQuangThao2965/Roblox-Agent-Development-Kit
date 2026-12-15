# RADK Core Rules

## Studio Safety & Isolation
- Always call `list_roblox_studios` and verify `game.Name` and `game.PlaceId` so you mutate the exact Studio window the user intends.
- Work directly in the user's active target place for game tasks; reserve `radk_playtest_sandbox.rbxlx` (`PlaceId == 0`) strictly for RADK's own internal self-tests.
- Use `Roblox_Studio` MCP and its built-in skills (`get_roblox_skill`) exclusively.

## Concurrency & Lock Safety
- Only one subagent or workflow may mutate or playtest a given `studio_id` at a time.
- Respect `<RADK_ROOT>/core/studio_lock.py` and the `radk-studio-lock` hook.
- Always stop playtesting (`start_stop_play` with `is_start: false`) before finishing or releasing a playtest lock.

## Real-Input Playtesting
- Always test gameplay using real player input (`character_navigation`, `user_keyboard_input`, `user_mouse_input`).
- Never substitute teleportation (`CFrame` assignment) or direct server/client function invocation for real player input.

## Token Efficiency Guardrails
- Run multi-step runtime assertions inside a single `execute_luau` call returning compact JSON.
- Deduplicate and bound console logs via `<RADK_ROOT>/core/console_dedup.py` (max 50 unique lines, `Error` and `Warn` first).
- Capture `screen_capture` only at key checkpoints (start, action, pass/fail), never in polling loops.
- Store evidence under `<RADK_ROOT>/evidence/<run_id>/` and reference file paths.
- Cap retries at 2 per failing step before escalating.
- If `Roblox_Studio` MCP disconnects, attempt bounded reconnection (max 2 retries via `list_roblox_studios`) while preserving Blender and local evidence access; never fabricate live test results.
- Automatically fix ordinary defects within scope without asking permission; if defects remain unresolved, mark `FAIL` (never `PASS`).

## Model Routing
- Delegate research and playtesting to `flash` / `flash_lite` subagents (`radk-researcher`, `radk-playtester`).
- Use `inherit` for coding (`radk-coder`) and `pro` for final review (`radk-reviewer`).
- Never specify unsupported exact model IDs or thinking levels in `invoke_subagent` or agent frontmatter.
