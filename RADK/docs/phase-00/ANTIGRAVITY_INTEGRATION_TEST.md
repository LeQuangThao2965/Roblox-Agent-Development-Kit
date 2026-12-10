# RADK Phase 00 â€” Antigravity Integration & Visual Smoke Tests

## 1. Smoke Tests Executed

1. **Language Server Plugin Inventory**:
   - `POST http://localhost:65019/exa.language_server_pb.LanguageServerService/GetAllPlugins` (with `BypassSandbox: true`) returned `swarm` (builtin).
2. **Roblox Studio MCP (Edit Mode, Read-Only)**:
   - `list_roblox_studios` -> `studio-fca26cc0`.
   - `get_studio_state` -> `Edit` mode.
   - `execute_luau` -> `place=<PRODUCTION_PLACE> placeId=<PROD_PLACE_ID> parts=2063`.
   - `screen_capture` -> `media_0.jpg` (verified model-readable via `read_file`).
   - `get_console_output` -> 111 lines, 96 unique, 14,385 bytes.
3. **Blender 5.1.1 Headless GLB Export**:
   - `make_truck_glb.py` -> `<RADK_ROOT>\sandbox\poc\truck_smoke.glb` (19,164 bytes, `RADK_GLB_OK`).
4. **Local PNG Evidence Artifact**:
   - Pillow generated `smoke_badge.png` (verified model-readable via `read_file`).
5. **Generative UI + WebGL PoC**:
   - Created `radk_visual_poc.html` with `ArtifactMetadata` (`UserFacing: true`), inlined base64 thumbnails (`studio_smoke.jpg`, `smoke_badge.png`), and a self-contained interactive WebGL 3D truck canvas (drag-to-orbit, zero external 3D CDN).

## 2. Visual Surface Distinction Matrix

| Surface | Mechanism | Model-Readable? | User-Visible? | Phase 00 Status |
| --- | --- | --- | --- | --- |
| **1. Native Inline Chat** | `<agent-embed src="file:///.../widget.html">` or Markdown image | No (HTML is for UI) | Yes (<=450px mobile / 800px desktop) | **VERIFIED** (artifact created) |
| **2. MCP App Rendering** | Tool `_meta.ui.resourceUri` (`ui://...`, `text/html;profile=mcp-app`) | Tool `content` only | Yes (isolated iframe) | **AVAILABLE BUT UNTESTED** |
| **3. Side-Panel Rendering** | Standalone artifact or MCP App `aux_pane` entrypoint | No | Yes (full-height pane) | **AVAILABLE BUT UNTESTED** |
| **4. External Browser Fallback** | `browser` subagent or `openLink()` | Via `browser` subagent | Yes | **AVAILABLE BUT UNTESTED** |
| **5. Model-Readable Image** | `read_file` on `.png`/`.jpg` or MCP tool image return | **Yes** | Not directly unless embedded | **VERIFIED** (`media_0.jpg`, `smoke_badge.png`) |
| **6. User-Visible Image** | Artifact image or `<img src="data:image/...">` inside HTML artifact | No | **Yes** | **VERIFIED** |
