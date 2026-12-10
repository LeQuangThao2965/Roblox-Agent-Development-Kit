# RADK Phase 00 â€” Existing Tools Audit

## 1. Roblox Studio MCP (`Roblox_Studio` â€” ACTIVE, 46 Tools + 14 Built-in Skills)

Live-tested against `studio-fca26cc0` (<PRODUCTION_PLACE>, `PlaceId=<PROD_PLACE_ID>`, Edit mode).

| Capability | Status | Exact Tool(s) & Schema Notes |
| --- | --- | --- |
| Studio Discovery & Multi-Studio | **VERIFIED** | `list_roblox_studios`, `set_active_studio(studio_id)`, `get_studio_state(studio_id)` |
| Edit / Client / Server Contexts | **VERIFIED** (Edit) / **AVAILABLE** (Client, Server) | `execute_luau(code, datamodel_type: "Edit"|"Client"|"Server", studio_id)`, `search_game_tree(datamodel_type, ...)` |
| Start / Stop Playtest | **AVAILABLE BUT UNTESTED** | `start_stop_play(is_start: boolean, studio_id)` (not called to preserve <PRODUCTION_PLACE>) |
| Character Navigation | **AVAILABLE BUT UNTESTED** | `character_navigation(datamodel_type: "Client", studio_id, x, y, z, instance_path, speed_multiplier)` |
| Keyboard & Mouse Input | **AVAILABLE BUT UNTESTED** | `user_keyboard_input(actions, datamodel_type: "Client")`, `user_mouse_input(actions, datamodel_type: "Client")`, plus `ropilot_keyboard_input`, `ropilot_keyboard_type`, `ropilot_mouse_click`, `ropilot_mouse_scroll` |
| ProximityPrompt Interaction | **PARTIAL** | No dedicated tool; achievable via `user_keyboard_input` (e.g., `E` key) or `execute_luau` (`fireproximityprompt` / `InputHoldBegin`) |
| Camera Control & Screenshots | **VERIFIED** | `screen_capture(capture_id, studio_id, camera_position?, look_at_position?)` â€” tested, returned `media_0.jpg` |
| Video Capture | **AVAILABLE BUT UNTESTED** | `video_capture(datamodel_type: "Client", is_start: boolean, studio_id)` |
| Console Inspection | **VERIFIED** | `get_console_output(studio_id)` â€” tested, returned 111 lines (96 unique, 14,385 bytes) |
| Runtime Metrics | **PARTIAL** | No dedicated metrics tool; `rbx-perf-profiling` / `rbx-scene-analysis` built-in skills + `execute_luau` |
| Asset Import & Upload | **AVAILABLE BUT UNTESTED** | `insert_asset`, `search_asset`, `upload_image`, `store_image`, `open_cloud_invoke`, `rbx-import-asset` skill |
| Script & Tree Operations | **AVAILABLE BUT UNTESTED** | `script_read`, `script_search`, `script_grep`, `multi_edit`, `inspect_instance`, `save_place` |
| Built-in Roblox Subagent | **AVAILABLE BUT UNTESTED** | `subagent(subagent_type, task, description, studio_id)` |

## 2. Other MCP Servers

- **`knowledge-graph` (ENABLED, 9 tools)**: `create_entities`, `create_relations`, `add_observations`, `delete_entities`, `delete_observations`, `delete_relations`, `read_graph`, `search_nodes`, `open_nodes`.
- **`blender` (DISABLED, 12 tools)**: Configured in `~/.gemini/antigravity/mcp/blender/`. Calling `get_addon_status` failed: `tool get_addon_status is not enabled for server blender`.
- **`ropilot` (UNREACHABLE, 39 tools)**: `ropilot_studio_connection` timed out after 2m15s. Excluded from RADK dependencies.
- **Other installed**: `firecrawl`, `thrixel`, `canva`, `forgegui`, `vidiq`, `obs`.

## 3. Local Development Infrastructure

| Tool | Version / Path | Status |
| --- | --- | --- |
| PowerShell | 5.1.26100.9818 | **VERIFIED** |
| Node.js / npm | v26.13.0 / 11.20.0 | **VERIFIED** |
| Python | 3.14.3 (`mcp 1.30.0`, `numpy 2.5.4`, `pillow 13.0.0`, `pydantic 2.14.3`, `uvicorn 0.54.0`) | **VERIFIED** |
| Blender | 5.1.1 (`C:\Program Files\Blender Foundation\Blender 5.1\blender.exe`) | **VERIFIED** (headless GLB export tested) |
| Git | 2.56.0.windows.4 | **VERIFIED** |
| FFmpeg / uv / VS Code | Installed | **VERIFIED** |
| `agy`, `rojo`, `wally`, `selene`, `stylua`, `lune`, `pnpm`, `gh` | Not found | **UNAVAILABLE** |

## 4. Reusable Local Assets

- `D:\Notebook\Project_Roblox\AI-Chat-Rules\Absolute Coding Rules.txt` (existing Roblox coding rules).
- `D:\claude-plugins\token-saving-mods` (reference patterns for token efficiency).
- `<USER_HOME>\.agents\skills\` (`ui-ux-expert`, `find-skills`, `understand*` suite).
