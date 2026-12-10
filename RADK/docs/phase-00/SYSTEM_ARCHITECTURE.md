# RADK Phase 00 â€” System Architecture

## 1. Layered Design (Account-Independent)

```text
+-------------------------------------------------------------------+
| 4. Workspace Overlay (<game>/.agents/)                            |
|    Project-specific rules, test scenarios, game-specific skills   |
+-------------------------------------------------------------------+
| 3. Antigravity Presentation & Plugin Layer                        |
|    plugins/ (skills, agents/*.md, rules/AGENTS.md, hooks.json)    |
|    MCP Apps (ui://) & Generative UI (<agent-embed>)               |
+-------------------------------------------------------------------+
| 2. Reusable MCP Servers (Stdio / FastMCP)                         |
|    radk-playtest-mcp | radk-blender-mcp | radk-viewer-mcp         |
+-------------------------------------------------------------------+
| 1. Deterministic Core Engines (<RADK_ROOT>\)                 |
|    Luau test harness | Blender headless scripts | Evidence store  |
|    Log deduplicator  | Studio concurrency lock  | Lifecycle PS1   |
+-------------------------------------------------------------------+
```

## 2. Key Architectural Decisions

- **No Ropilot Dependency**: All Studio automation uses `Roblox_Studio` MCP + deterministic Luau harnesses.
- **No Unnecessary Middleware**: Native Antigravity plugin discovery (`~/.gemini/config/plugins/` or `plugins.json`) and `Stdio` MCP servers are used directly.
- **Studio Concurrency Safety**: A `PreToolUse` hook / lockfile ensures only one subagent mutates or playtests `studio_id` at a time.
- **Client-Agnostic Core**: Layer 1 & Layer 2 (Python FastMCP + Luau + Blender CLI) can be reused by other MCP-compatible AI clients without rewriting business logic.
