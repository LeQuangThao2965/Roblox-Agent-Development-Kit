# RADK Phase 00 â€” Capability Gap Analysis

| Target Capability | Current State | Gap / What Needs to Be Built | Priority |
| --- | --- | --- | --- |
| Autonomous Studio Dev | `Roblox_Studio` MCP provides 46 tools + 14 skills | RADK rules, skills, and subagent routing so Antigravity selects the right Studio tool deterministically. | P0 |
| Structured Playtesting (Vehicle, NPC, GUI, ProximityPrompt) | `start_stop_play`, `execute_luau`, `user_keyboard_input`, `user_mouse_input`, `character_navigation` exist | Deterministic Luau test harness (`radk-playtest`) with structured JSON pass/fail output, ProximityPrompt helper, and timeout/cleanup guards. | P0 |
| Console & Error Deduplication | `get_console_output` returns raw text (111 lines / 14 KB in smoke test) | Bounded log parser/deduplicator returning unique errors + counts instead of raw dumps. | P0 |
| Studio Concurrency Guard | Multiple subagents could call `Roblox_Studio` concurrently | `PreToolUse` hook or MCP lockfile/mutex serializing mutating Studio/playtest calls. | P0 |
| Blender Procedural Geometry | Blender 5.1.1 works headless; `blender` MCP is disabled | Headless Blender CLI runner + Python MCP wrapper (`radk-blender`) exporting `.glb`/`.fbx` + metadata without needing the disabled `blender` MCP. | P1 |
| Interactive 3D & Evidence Viewer | Generative UI (`<agent-embed>`) + WebGL verified; MCP App `ui://` untested | `radk-viewer` MCP server with `ui://` resource (`text/html;profile=mcp-app`) for interactive GLB/3D inspection and playtest evidence timelines. | P1 |
| Account-Independent Packaging | `<RADK_ROOT>\` created; `agy` CLI missing | PowerShell lifecycle scripts (`install.ps1`, `doctor.ps1`, `repair.ps1`, `update.ps1`, `backup.ps1`, `uninstall.ps1`) + `plugins.json` registration. | P1 |
| Local Static Analysis (`selene`, `stylua`, `rojo`) | Not installed | Optional toolchain installer in `doctor.ps1` / `install.ps1` (not required for Phase 01). | P2 |
