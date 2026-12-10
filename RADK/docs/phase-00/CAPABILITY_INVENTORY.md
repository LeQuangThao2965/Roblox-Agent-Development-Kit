# RADK Phase 00 â€” Capability Inventory

Audit date: 2026-12-06 | Environment: Windows (PowerShell 5.1.26100.9818)

## 1. Antigravity Platform & Customization Capabilities

| Capability | Status | Evidence / Notes |
| --- | --- | --- |
| Antigravity App | **VERIFIED** | `<USER_HOME>\AppData\Local\Programs\antigravity\Antigravity.exe` v2.38.0.0; Language Server `hub-2.38.0` on `localhost:65019`. |
| Antigravity CLI (`agy`) | **UNAVAILABLE** | `agy` not found in `PATH` or standard install paths; `~/.gemini/antigravity-cli` absent. `agy plugin validate/install` cannot run locally yet. |
| Plugin Discovery & Manifest | **VERIFIED** | `plugin.json` (JSONC) in `.agents/plugins/<name>/` or `~/.gemini/config/plugins/<name>/`. Verified via `GetAllPlugins` LS RPC (returned `swarm`). |
| Skills (`SKILL.md`) | **VERIFIED** | Progressive disclosure (name + description at startup; full body on demand). Discovered in `.agents/skills/` and `~/.gemini/config/skills/`. |
| Custom Agents (`.md`) | **VERIFIED** | Discovered in `.agents/agents/` and `~/.gemini/config/agents/`. YAML frontmatter: `name`, `description`, `tools`, `model` (`inherit`/`flash`/`pro`), `subagent`, `mainAgent`, `commandExecutionPolicy`, `mcpServers`, `skills`/`plugins`. |
| Subagent Invocation (`invoke_subagent`) | **VERIFIED** | Built-in tool supports `Model`: `inherit`, `flash_lite`, `flash`, `pro`; `Workspace`: `inherit`, `branch`, `share`. Nesting limit: 10 levels. |
| Lifecycle Hooks (`hooks.json`) | **VERIFIED** | Documented in `hooks.md`: `SessionStart`, `PreToolUse`, `PostToolUse`, `PreInvocation`, `PostInvocation`, `Stop`. `type: "command"` only, synchronous. |
| MCP Support (Stdio & Streamable HTTP) | **VERIFIED** | `mcp_config.json` in `~/.gemini/config/` or `<plugin>/mcp_config.json`. `${PLUGIN_ROOT}` and `${PLUGIN_DATA}` supported. Legacy SSE unsupported. |
| MCP Apps (`ui://`) | **AVAILABLE BUT UNTESTED** | Documented in `mcp-app-development/SKILL.md`: `text/html;profile=mcp-app`, 10 MiB HTML cap, 1 MiB `CallToolResult` trajectory cap, `aux_pane` & `global` entrypoints. Not live-tested with a custom server in Phase 00. |
| Inline Generative UI (`<agent-embed>`) | **VERIFIED** | Self-contained HTML artifact with `ArtifactMetadata` + allowlisted `https://www.gstatic.com/antigravity/web/dev/tailwindcss.min.js`. |
| WebGL / 3D Canvas | **VERIFIED** | Self-contained WebGL shader/canvas works inside `radk_visual_poc.html` without external CDNs. |
| Terminal Sandbox | **VERIFIED** | Blocks network access and writes outside workspace (e.g., `<RADK_ROOT>` and `localhost:65019` required `BypassSandbox: true`). |
| Account-Independent Config | **VERIFIED** | `~/.gemini/config/` & `.agents/` are separate from `oauth_creds.json` and `google_accounts.json`. |

## 2. Machine-Readable Summary

```json
{
  "antigravity_app_version": "2.38.0.0",
  "antigravity_ls_version": "hub-2.38.0",
  "agy_cli_installed": false,
  "radk_root": "<RADK_ROOT>",
  "radk_root_writable": true,
  "subagent_model_tiers": ["inherit", "flash_lite", "flash", "pro"],
  "custom_agent_frontmatter_models": ["inherit", "flash", "pro"],
  "mcp_app_live_tested": false,
  "generative_ui_webgl_poc": true
}
```
