"""GLB & FBX exporter for Roblox Studio."""

from __future__ import annotations

from contextlib import contextmanager
from pathlib import Path

import bpy


def _select_collection(col_name: str) -> int:
    bpy.ops.object.select_all(action="DESELECT")
    col = bpy.data.collections.get(col_name)
    if not col:
        return 0
    count = 0
    for o in col.objects:
        if o.type == "MESH":
            o.select_set(True)
            count += 1
    return count


@contextmanager
def _portable_palette():
    """Export authored PBR factors for procedural RADK shaders; restore render nodes afterward."""
    materials = {
        slot.material
        for obj in bpy.context.selected_objects
        for slot in obj.material_slots
        if slot.material and slot.material.get("radk_export_palette")
    }
    disconnected = []
    try:
        for material in materials:
            tree = material.node_tree
            for node in tree.nodes:
                if node.type != "BSDF_PRINCIPLED":
                    continue
                for name in ("Base Color", "Normal"):
                    for link in list(node.inputs[name].links):
                        disconnected.append((tree, link.from_socket, link.to_socket))
                        tree.links.remove(link)
        yield
    finally:
        for tree, source, target in disconnected:
            tree.links.new(source, target)


def export_roblox_bundle(out_dir: Path, asset_name: str) -> dict[str, str | None]:
    out_dir.mkdir(parents=True, exist_ok=True)
    glb_path = out_dir / f"{asset_name}.glb"
    fbx_path = out_dir / f"{asset_name}.fbx"
    col_path = out_dir / f"{asset_name}_collision.glb"

    vis_count = _select_collection("Asset")
    if vis_count == 0:
        raise RuntimeError("No visual meshes in 'Asset' collection to export")

    with _portable_palette():
        bpy.ops.export_scene.gltf(
            filepath=str(glb_path),
            export_format="GLB",
            use_selection=True,
            export_apply=True,
            export_yup=True,
        )

        bpy.ops.export_scene.fbx(
            filepath=str(fbx_path),
            use_selection=True,
            use_mesh_modifiers=True,
            apply_unit_scale=True,
            path_mode="COPY",
            embed_textures=True,
        )

    col_count = _select_collection("Collision")
    if col_count > 0:
        bpy.ops.export_scene.gltf(
            filepath=str(col_path),
            export_format="GLB",
            use_selection=True,
            export_apply=True,
            export_yup=True,
        )
    else:
        col_path = None

    return {
        "glb_path": str(glb_path),
        "fbx_path": str(fbx_path),
        "collision_glb_path": str(col_path) if col_path else None,
    }
