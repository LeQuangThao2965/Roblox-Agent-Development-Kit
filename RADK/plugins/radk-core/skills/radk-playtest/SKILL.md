---
name: radk-playtest
description: Deterministic real-input Roblox Studio playtest runbook. Use when running gameplay tests, ProximityPrompt/vehicle/GUI checks, or verifying runtime behavior in an isolated test place.
---

# RADK Deterministic Playtest

1. **Isolate & Lock**:
   - Call `list_roblox_studios` and verify `game.Name` / `game.PlaceId` via `execute_luau` (`Edit`) so production places are never mutated.
   - Acquire lock via `python <RADK_ROOT>/core/studio_lock.py acquire --studio-id <id> --owner <owner> --mode playtest`.
2. **Start & Checkpoint #1**:
   - Call `start_stop_play(is_start=true, studio_id=<id>)`.
   - Capture `screen_capture(capture_id="RADK_Start", studio_id=<id>)`.
3. **Real Player Input (Required)**:
   - Use `character_navigation`, `user_keyboard_input`, and `user_mouse_input` (`datamodel_type="Client"`).
   - Never substitute teleportation (`CFrame` assignment) or direct function calls for real input.
4. **Checkpoint #2 & Bounded Assertions**:
   - Capture `screen_capture(capture_id="RADK_AfterInput", studio_id=<id>)`.
   - Run a single `execute_luau` (`Client`) assertion script returning compact JSON.
5. **Evidence & Cleanup (Always)**:
   - Collect `get_console_output(studio_id=<id>)` and pipe through `<RADK_ROOT>/core/console_dedup.py`.
   - Save artifacts via `<RADK_ROOT>/core/evidence_store.py`.
   - Call `start_stop_play(is_start=false, studio_id=<id>)`, verify `Edit` mode, and release lock.
