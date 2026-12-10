# RADK Viewer Rules

## Automatic Visual Evidence Display
- After creating or modifying a 3D asset (`radk-blender`), automatically call `viewer_preview_asset` or `viewer_compare` when visual inspection is relevant.
- When presenting reference images and 4-angle asset contact sheets in chat or reports, always show them as separate images; never merge differently sized images into a single composite image (which shrinks the 4-angle asset views).
- After completing a Roblox Studio playtest (`radk-core`), automatically call `viewer_playtest_report` to surface screenshots, assertions, and bounded console logs.
- Never embed raw `.glb` or base64 image binaries into model context; let the MCP App UI fetch binaries on demand via the app-only `viewer_load_blob` tool.
- If `radk-viewer-mcp` is unavailable, gracefully fall back to the local Web Viewer (`python -m radk_viewer.web_fallback --port 18765`).
