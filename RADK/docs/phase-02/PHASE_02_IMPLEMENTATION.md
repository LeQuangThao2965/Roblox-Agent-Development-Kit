# RADK Phase 02 â€” Implementation Summary (`radk-blender`)

## 1. Portable Core & Public Git Preparation
- `core/studio_lock.py`, `core/evidence_store.py`, `plugins/radk-core/hooks/studio_lock_hook.py`: resolve `RADK_ROOT` dynamically (`RADK_ROOT` env -> `.radk_root` -> relative parent).
- `scripts/install.ps1`, `doctor.ps1`, `uninstall.ps1`: portable `$PSScriptRoot` derivation, `-Plugin all|radk-core|radk-blender`, in-place copy, and `.radk_root` breadcrumb.
- `.gitignore`, `LICENSE` (MIT), `README.md`, `integrations/opencode/opencode.json.example`.

## 2. Reusable Blender Pipeline (`packages/radk_blender/`)
- `blender_runner.py`: portable Blender 5.x CLI discovery (`RADK_BLENDER_BIN` -> `PATH` -> OS defaults) and JSON marker extraction.
- `glb_verifier.py`: pure-Python GLB/FBX parser verifying Roblox budgets (`<= 10,000` tris/mesh, `<= 20 MB`, `TEXCOORD_0`, stud dimensions `meters / 0.28`).
- `blender_scripts/common_bmesh.py`, `mesh_inspector.py`, `multi_angle_render.py`, `export_asset.py`, `presets.py`, `run_stage.py`: stylized `bpy`/`bmesh` modeling, 4-angle `BLENDER_EEVEE` rendering, automatic defect detection & repair (z-fighting, clipping, inverted normals, missing UVs, off-palette materials, unapplied scale, grounding), and GLB/FBX export.
- `pipeline.py`: orchestrates **Build -> Render (Before) -> Inspect & Fix -> Re-render (After) -> Export -> Verify** with 2x2 labeled contact sheets.
- `studio_import_verify.py`: generates Roblox Studio `Edit`-mode Luau verification script.
- `mcp_server.py`: FastMCP Stdio server (`radk-blender-mcp`) with 5 tools (`blender_build_asset`, `blender_render_views`, `blender_inspect_and_fix`, `blender_export_roblox`, `blender_run_pipeline`).

## 3. `radk-blender` Plugin (`plugins/radk-blender/`)
- `plugin.json`, `assets/logo.svg`, `README.md`, `rules/AGENTS.md`, `mcp_config.json`, `server/mcp_entry.py`
- Skills: `radk-blender-modeling`, `radk-blender-qa`, `radk-blender-export`
- Agent: `radk-asset-artist` (`inherit`)
