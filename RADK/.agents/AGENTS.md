# RADK Workspace Discovery

This repository contains the **Roblox Autonomous Development Kit (RADK)**:
- `core/`: Client-agnostic Python & Luau engines (`studio_lock.py`, `console_dedup.py`, `evidence_store.py`, `resilience.py`, `validate_plugin.py`, `playtest_harness.lua`).
- `packages/radk_blender/`: Headless Blender 5.x stylized modeling, multi-angle QA, auto-repair, and GLB/FBX export (`radk-blender-mcp`).
- `packages/radk_viewer/`: Interactive Three.js GLB & playtest evidence MCP App (`radk-viewer-mcp`) + standalone web fallback (`python -m radk_viewer.web_fallback`).
- `plugins/`: Antigravity plugins `radk-core`, `radk-blender`, `radk-viewer`.
- `scripts/`: Portable `install.ps1`, `doctor.ps1`, `repair.ps1`, `update.ps1`, `backup.ps1`, `uninstall.ps1`, `security_scan.py`.

If plugins are not yet installed on the current account, run:
`powershell -ExecutionPolicy Bypass -File .\scripts\install.ps1 -Plugin all`
`powershell -ExecutionPolicy Bypass -File .\scripts\doctor.ps1 -Plugin all`
