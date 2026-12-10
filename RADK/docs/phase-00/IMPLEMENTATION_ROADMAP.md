# RADK Phase 00 â€” Implementation Roadmap

## Phase 01 â€” Core Foundation & Playtest Harness (Recommended First)
**Scope**:
1. Create `<RADK_ROOT>\scripts\` (`install.ps1`, `doctor.ps1`, `uninstall.ps1`).
2. Build `radk-core` plugin:
   - `rules/AGENTS.md` (Studio safety, concurrency, token guardrails).
   - `hooks.json` (`PreToolUse` Studio concurrency lock).
   - `agents/` (`radk-researcher.md`, `radk-playtester.md`, `radk-coder.md`).
   - Deterministic Luau playtest harness + bounded console deduplicator.
3. **Acceptance Criteria**:
   - `doctor.ps1` passes all checks.
   - `GetAllPlugins` discovers `radk-core`.
   - Playtest harness executes a non-destructive smoke scenario in a test place and returns bounded JSON + checkpoint screenshot.

## Phase 02 â€” Blender Headless Pipeline (`radk-blender`)
- Python FastMCP server wrapping Blender 5.1.1 headless (`--background --python`) for procedural geometry -> `.glb` + metadata.

## Phase 03 â€” Interactive MCP App Viewer (`radk-viewer`)
- Self-contained `ui://` MCP App (`text/html;profile=mcp-app`) with Three.js GLB inspector and playtest evidence timeline, plus `aux_pane` entrypoint.

## Phase 04 â€” Portability & Polish
- `repair.ps1`, `update.ps1`, `backup.ps1`, multi-account verification, and optional `selene`/`stylua` integration.
