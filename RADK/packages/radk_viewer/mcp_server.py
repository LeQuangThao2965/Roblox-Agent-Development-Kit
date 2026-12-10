"""FastMCP Stdio server for RADK Interactive Viewer (Antigravity MCP Apps)."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from mcp.server.fastmcp import FastMCP

from .evidence_index import list_evidence, load_safe_blob

APP_URI = "ui://radk-viewer/app.html"
UI_HTML_PATH = Path(__file__).resolve().parent / "ui" / "dist" / "app.html"

INLINE_META = {"ui": {"resourceUri": APP_URI}}
PANE_META = {
    "ui": {"resourceUri": APP_URI},
    "com.google.antigravity/ui": {
        "entrypoints": [
            {"type": "aux_pane", "title": "RADK Viewer"},
            {"type": "global", "title": "RADK Viewer"},
        ]
    },
}
APP_ONLY_META = {"ui": {"visibility": ["app"]}}

mcp = FastMCP("radk-viewer-mcp")


@mcp.resource(
    APP_URI,
    name="RADK Interactive Viewer",
    mime_type="text/html;profile=mcp-app",
    meta={"ui": {"prefersBorder": False}},
)
def app_html() -> str:
    if not UI_HTML_PATH.exists():
        return "<html><body><h3>RADK Viewer UI not built (run npm run build in packages/radk_viewer/ui)</h3></body></html>"
    return UI_HTML_PATH.read_text(encoding="utf-8")


@mcp.tool(title="Open RADK Viewer", meta=PANE_META)
def viewer_open_studio(mode: str = "overview") -> dict[str, Any]:
    """Open the RADK Interactive Viewer in the side pane or sidebar with all local 3D & playtest evidence."""
    idx = list_evidence()
    return {
        "mode": mode,
        "assets": idx["assets"],
        "playtests": idx["playtests"],
        "selectedAsset": idx["assets"][-1] if idx["assets"] else None,
        "selectedPlaytest": idx["playtests"][-1] if idx["playtests"] else None,
    }


@mcp.tool(title="Preview 3D Asset", meta=INLINE_META)
def viewer_preview_asset(asset_name: str = "") -> dict[str, Any]:
    """Render an interactive Three.js GLB preview, dimensions, materials, and QA results inline in chat."""
    idx = list_evidence()
    assets = idx["assets"]
    selected = next((a for a in reversed(assets) if asset_name and asset_name.lower() in a["name"].lower()), None)
    if selected is None and assets:
        selected = assets[-1]
    return {"mode": "asset", "assets": assets, "selectedAsset": selected}


@mcp.tool(title="Compare Asset Visuals", meta=INLINE_META)
def viewer_compare(asset_name: str = "") -> dict[str, Any]:
    """Display side-by-side Reference vs 3D and Before vs After comparisons inline in chat."""
    idx = list_evidence()
    assets = idx["assets"]
    selected = next((a for a in reversed(assets) if asset_name and asset_name.lower() in a["name"].lower()), None)
    if selected is None and assets:
        selected = assets[-1]
    return {"mode": "compare", "assets": assets, "selectedAsset": selected}


@mcp.tool(title="Show Playtest Report", meta=INLINE_META)
def viewer_playtest_report(run_id: str = "") -> dict[str, Any]:
    """Display compact Roblox Studio playtest report with screenshots, assertions, and console logs inline in chat."""
    idx = list_evidence()
    pts = idx["playtests"]
    selected = next((p for p in reversed(pts) if run_id and run_id.lower() in p["run_id"].lower()), None)
    if selected is None and pts:
        selected = pts[-1]
    return {"mode": "playtest", "playtests": pts, "selectedPlaytest": selected}


@mcp.tool(title="List RADK Evidence")
def viewer_list_evidence() -> dict[str, Any]:
    """List available local 3D asset and playtest evidence bundles."""
    idx = list_evidence()
    return {
        "asset_count": len(idx["assets"]),
        "playtest_count": len(idx["playtests"]),
        "assets": [{"name": a["name"], "run_id": a["run_id"], "glb_path": a["glb_path"]} for a in idx["assets"]],
        "playtests": [{"run_id": p["run_id"], "passed": p["result"].get("passed")} for p in idx["playtests"]],
    }


@mcp.tool(meta=APP_ONLY_META)
def viewer_load_blob(path: str) -> dict[str, Any]:
    """App-only tool: stream local GLB or image bytes to the UI iframe without polluting model context."""
    return load_safe_blob(path)


def main() -> None:
    mcp.run(transport="stdio")


if __name__ == "__main__":
    main()
