# RADK

Use the repository-local RADK skills. Install them with `python integrations/codex/install.py` if the project skills are missing. Canonical skill and role files live under `plugins/`.

- For Studio work, apply `radk-studio-ops` and the Studio safety, locking and real-input rules in `plugins/radk-core/rules/AGENTS.md`. On Codex, acquire the shared lock explicitly for the full edit or playtest and release it after confirming Edit mode. Use the connected Roblox Studio MCP.
- For a gameplay request, select `radk-playtest` and `radk-evidence`. For 3D requests, select the applicable Blender modeling, art direction, export and review skills. Apply the Blender QA rules and keep Technical QA and Artistic QA independent.
- Use `radk-viewer-evidence` after producing assets or runtime evidence. If the host lacks the MCP App UI, use the loopback Web Viewer and inspect its output.
- When independent review or research benefits from delegation, assign one bounded task per agent and pass only the paths and evidence it needs. Adapt existing roles in `plugins/radk-core/agents/` and `plugins/radk-blender/agents/` as task instructions. Keep Studio mutation with one owner. Use harness-native delegation with inherited model defaults, subject to the host's delegation policy.
