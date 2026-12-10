# RADK Phase 00 â€” Risks and Blockers

| Risk / Blocker | Severity | Observed Evidence / Impact | Mitigation |
| --- | --- | --- | --- |
| **`agy` CLI Not Installed** | Medium | `agy` not found; cannot run `agy plugin validate --strict` locally. | Validate `plugin.json` / `hooks.json` via Python JSON schema script in `doctor.ps1`, or install `agy` CLI. |
| **`blender` MCP Disabled** | Medium | `get_addon_status` failed ("not enabled for server blender"). | Do not depend on `blender` MCP; use Blender 5.1.1 headless CLI directly in `radk-blender`. |
| **`Roblox_Studio` MCP Latency** | Medium | `get_studio_state` / `execute_luau` took ~16m19s when Studio was backgrounded/busy, then responded in <2s. | Ensure Studio is open/focused; add timeout & retry-cap handling in RADK. |
| **Custom Agent `tools` Bug** | High | Official `subagents.md` warns misspelled tool names in `tools` frontmatter can hang subagents. | Automated tool-name validator in `doctor.ps1`. |
| **Windows Terminal Sandbox** | Low | Blocks writes to `<RADK_ROOT>` and `localhost:65019` LS calls unless `BypassSandbox: true`. | Document in `doctor.ps1`; keep workspace `.agents/` as primary project overlay. |
| **MCP App 1 MiB Trajectory Cap** | Low | `CallToolResult` >1 MiB is not sent to MCP App. | Pass file/resource IDs and fetch large GLB/evidence via app-only tools. |
