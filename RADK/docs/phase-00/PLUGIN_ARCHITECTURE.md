# RADK Phase 00 â€” Plugin Architecture Evaluation

## 1. Evaluation of Proposed 6-Plugin Structure

The prompt proposed 6 plugins: `radk-core`, `radk-agents`, `radk-playtest`, `radk-evidence`, `radk-blender`, `radk-viewer`.

**Findings from Antigravity's Plugin System (`plugins.md`, `build-plugins.md`)**:
- Every enabled plugin spawns its own MCP server process(es) and namespaces tools as `<plugin>_<server>`.
- Splitting `radk-core`, `radk-agents`, `radk-playtest`, and `radk-evidence` into 4 separate plugins fragments tightly coupled Luau playtesting, evidence capture, and agent routing, forcing users to toggle 4 switches and multiplying idle MCP processes.

## 2. Recommended Architecture: 3 Cohesive Plugins

| Plugin | Contents | Rationale |
| --- | --- | --- |
| **`radk-core`** | `rules/AGENTS.md`, core skills, custom `agents/*.md`, `hooks.json` (Studio lock + retry guard), deterministic `radk-playtest` & `radk-evidence` (log dedup, bounded JSON) | Single cohesive unit for Roblox Studio development, playtesting, and evidence collection. |
| **`radk-blender`** | Headless Blender 5.1.1 procedural geometry skills + `radk-blender` MCP server | Optional 3D asset pipeline; independent of Studio playtesting. |
| **`radk-viewer`** | `radk-viewer` MCP App (`ui://` Three.js GLB + evidence timeline viewer) | Isolated presentation layer; can be toggled or updated without touching core/blender. |

*Internal modules inside `<RADK_ROOT>\packages\` remain cleanly separated so splitting into 6 plugins later is trivial if ever needed.*
