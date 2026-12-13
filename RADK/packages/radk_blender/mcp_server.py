"""FastMCP Stdio server for RADK Blender Asset Pipeline (Antigravity & OpenCode)."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from mcp.server.fastmcp import FastMCP

from .blender_runner import run_blender_script
from .glb_verifier import extract_preview_mesh, verify_glb
from .pipeline import RUN_STAGE_SCRIPT, run_pipeline
from .studio_import_verify import build_studio_cleanup_luau, build_studio_verify_luau, compute_avatar_scale_metrics

mcp = FastMCP("radk-blender-mcp")


@mcp.tool()
def blender_build_asset(preset: str, out_dir: str, inject_defects: bool = False) -> dict[str, Any]:
    """Build a stylized Roblox asset preset in headless Blender and save .blend."""
    args = ["build", "--preset", preset, "--out-dir", out_dir]
    if inject_defects:
        args.append("--inject-defects")
    return run_blender_script(RUN_STAGE_SCRIPT, args)


@mcp.tool()
def blender_render_views(blend_path: str, out_dir: str, prefix: str = "view", resolution: int = 512) -> dict[str, Any]:
    """Render 4 QA angles (front_34, back_34, side_right, top_iso) of a .blend file."""
    return run_blender_script(
        RUN_STAGE_SCRIPT,
        ["inspect_fix", "--blend", blend_path, "--out-dir", out_dir, "--asset-name", prefix, "--render-prefix", prefix, "--resolution", str(resolution)],
    )


@mcp.tool()
def blender_inspect_and_fix(blend_path: str, out_dir: str, asset_name: str, max_tris: int = 10000) -> dict[str, Any]:
    """Detect and auto-fix z-fighting, clipping, inverted normals, missing UVs, off-palette materials, and grounding."""
    return run_blender_script(
        RUN_STAGE_SCRIPT,
        ["inspect_fix", "--blend", blend_path, "--out-dir", out_dir, "--asset-name", asset_name, "--max-tris", str(max_tris)],
    )


@mcp.tool()
def blender_export_roblox(glb_path: str, fbx_path: str | None = None) -> dict[str, Any]:
    """Verify exported GLB/FBX against Roblox Studio triangle, UV, scale, and file-size budgets."""
    return verify_glb(Path(glb_path), Path(fbx_path) if fbx_path else None)


@mcp.tool()
def blender_build_studio_scale_check(
    glb_path: str,
    pos_x: float = 0.0,
    pos_z: float = -12.0,
    rig_type: str = "R6",
) -> dict[str, Any]:
    """Generate Edit-Mode Luau to measure asset scale beside Roblox's 2012 Blocky Avatar rig (no Playtest needed)."""
    path = Path(glb_path)
    preview = extract_preview_mesh(path)
    return {
        "scale_metrics": compute_avatar_scale_metrics(preview["bounds_studs"]),
        "setup_luau": build_studio_verify_luau(path, pos_x=pos_x, pos_z=pos_z, spawn_reference_rig=True, rig_type=rig_type),
        "cleanup_luau": build_studio_cleanup_luau(preview["name"]),
    }


@mcp.tool()
def blender_run_pipeline(
    preset: str,
    out_dir: str,
    inject_defects: bool = False,
    max_tris: int = 10000,
    resolution: int = 512,
    reference: str | None = None,
) -> dict[str, Any]:
    """Run full Build -> Render (Before) -> Inspect & Fix -> Re-render (After) -> Export -> Verify pipeline."""
    return run_pipeline(
        preset=preset,
        out_dir=Path(out_dir),
        inject_defects=inject_defects,
        max_tris=max_tris,
        resolution=resolution,
        reference=Path(reference) if reference is not None else None,
    )


def main() -> None:
    mcp.run(transport="stdio")


if __name__ == "__main__":
    main()
