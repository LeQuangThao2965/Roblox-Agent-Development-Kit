# RADK Phase 03 — Implementation Summary (`radk-viewer`)

## 1. Reusable Viewer Package (`packages/radk_viewer/`)
- `ui/` (`package.json`, `src/main.ts`, `src/styles.css`, `build.mjs`): single-file `dist/app.html` (~1.1 MiB) bundling Three.js (`OrbitControls`, `GLTFLoader`, `AnimationMixer`), `@modelcontextprotocol/ext-apps`, and responsive CSS variables.
- `evidence_index.py`: discovers 3D asset & playtest evidence under `<RADK_ROOT>/evidence/` and streams `.glb`/`.png`/`.jpg` via `load_safe_blob` (strictly confined to `evidence/` and `sandbox/`).
- `mcp_server.py`: FastMCP Stdio server (`radk-viewer-mcp`) exposing `ui://radk-viewer/app.html` (`text/html;profile=mcp-app`), `viewer_open_studio` (`aux_pane` + `global`), `viewer_preview_asset`, `viewer_compare`, `viewer_playtest_report`, `viewer_list_evidence`, and app-only `viewer_load_blob` (`visibility: ["app"]`).
- `web_fallback.py`: standalone HTTP server (`python -m radk_viewer.web_fallback --port 18765`) for OpenCode and external browsers.

## 2. `radk-viewer` Plugin (`plugins/radk-viewer/`)
- `plugin.json`, `assets/logo.svg`, `README.md`, `mcp_config.json`, `server/mcp_entry.py`
- `rules/AGENTS.md`: auto-display visual evidence after 3D asset creation/modification or playtesting; never embed raw binaries in model context.
- `skills/radk-viewer-evidence/SKILL.md`
