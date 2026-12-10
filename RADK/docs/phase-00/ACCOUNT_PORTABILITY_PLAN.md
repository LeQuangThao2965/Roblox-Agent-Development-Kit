# RADK Phase 00 â€” Account Portability Plan

## 1. Storage & Separation

- **RADK Root**: `<RADK_ROOT>\` (verified writable, 98.6 GB free on `D:`).
- **Account-Bound Files (NEVER touched or copied by RADK)**:
  - `<USER_HOME>\.gemini\oauth_creds.json`
  - `<USER_HOME>\.gemini\google_accounts.json`
  - `<USER_HOME>\.gemini\antigravity\mcp_oauth_tokens.json`
  - `<USER_HOME>\.gemini\config\config.json` (never hand-edited; managed by Antigravity LS).

## 2. Lifecycle Scripts (`<RADK_ROOT>\scripts\`)

- `install.ps1`: Registers/links `radk-core`, `radk-blender`, `radk-viewer` into `~/.gemini/config/plugins/` (or `plugins.json`) without overwriting existing user configs.
- `doctor.ps1`: Verifies Blender 5.1.1, Python 3.14+, `mcp` package, `Roblox_Studio` MCP availability, and `<RADK_ROOT>\` integrity.
- `repair.ps1`: Re-creates missing junctions/symlinks and validates `plugin.json` / `mcp_config.json` syntax.
- `update.ps1`: Pulls/updates RADK core and refreshes MCP servers.
- `backup.ps1`: Archives `<RADK_ROOT>\` (excluding `sandbox/` and secrets) to a timestamped `.zip`.
- `uninstall.ps1`: Cleanly removes RADK plugin links from `~/.gemini/config/plugins/` without touching user settings.

## 3. Multi-Account Portability Test Plan

1. Run `doctor.ps1` on Account A -> record baseline.
2. Switch Google account in Antigravity App (or test on a fresh Windows user profile).
3. Run `install.ps1` + `doctor.ps1` -> verify `GetAllPlugins` discovers RADK plugins and `Roblox_Studio` MCP works without rebuilding RADK.
