---
name: radk-viewer-evidence
description: Inspect GLB assets, compare reference and QA images, and present Roblox Studio playtest evidence using the MCP App or local Web Viewer.
---

# RADK Viewer Evidence Display

1. **Inline 3D Preview**: Call `viewer_preview_asset(asset_name=...)` to render the interactive Three.js GLB viewer + dimensions + materials + QA status inline in chat.
2. **Visual Comparisons**: Call `viewer_compare(asset_name=...)` for side-by-side Reference vs 3D and Before vs After QA comparisons.
3. **Playtest Reports**: Call `viewer_playtest_report(run_id=...)` to display Roblox Studio screenshots, Client/Server assertions, and deduplicated console logs.
4. **Side Pane / Sidebar**: Call `viewer_open_studio()` where the host exposes the RADK side pane.
5. **Browser Fallback**: If the host renders no MCP App, set `PYTHONPATH` to the repository's `packages` directory and run `python -m radk_viewer.web_fallback --port 18765` from the repository root. Open `http://127.0.0.1:18765/` and verify the actual page.
