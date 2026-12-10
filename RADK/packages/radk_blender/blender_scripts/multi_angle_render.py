"""Headless multi-angle EEVEE renderer for RADK Blender QA."""

from __future__ import annotations

import math
from pathlib import Path

import bpy
from mathutils import Vector


def _asset_meshes() -> list[bpy.types.Object]:
    col = bpy.data.collections.get("Asset")
    if col:
        return [o for o in col.objects if o.type == "MESH"]
    return [o for o in bpy.context.scene.objects if o.type == "MESH" and not o.name.startswith("UCX_")]


def _setup_lighting_and_world() -> None:
    scene = bpy.context.scene
    scene.render.engine = "BLENDER_EEVEE"
    if hasattr(scene, "eevee") and hasattr(scene.eevee, "taa_render_samples"):
        scene.eevee.taa_render_samples = 16

    if not scene.world:
        scene.world = bpy.data.worlds.new("RADK_World")
    scene.world.use_nodes = True
    bg = scene.world.node_tree.nodes.get("Background")
    if bg:
        bg.inputs["Color"].default_value = (0.16, 0.18, 0.22, 1.0)
        bg.inputs["Strength"].default_value = 1.0

    # Remove old QA lights
    for obj in list(bpy.data.objects):
        if obj.name.startswith("RADK_QA_"):
            bpy.data.objects.remove(obj, do_unlink=True)

    def _add_sun(name: str, energy: float, rot_deg: tuple[float, float, float], color=(1, 1, 1)) -> None:
        ld = bpy.data.lights.new(name=name, type="SUN")
        ld.energy = energy
        ld.color = color
        lo = bpy.data.objects.new(name, ld)
        lo.rotation_euler = tuple(math.radians(a) for a in rot_deg)
        scene.collection.objects.link(lo)

    _add_sun("RADK_QA_Key", 3.2, (50, 0, 35), (1.0, 0.98, 0.94))
    _add_sun("RADK_QA_Fill", 1.2, (60, 0, -135), (0.8, 0.9, 1.0))
    _add_sun("RADK_QA_Rim", 1.4, (35, 0, 180), (1.0, 0.95, 0.85))

    # Add subtle studio floor disk outside Asset/Collision collections
    bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=12.0, depth=0.02, location=(0.0, 0.0, -0.012))
    floor = bpy.context.active_object
    floor.name = "RADK_QA_Floor"
    f_mat = bpy.data.materials.get("RADK_QA_FloorMat") or bpy.data.materials.new("RADK_QA_FloorMat")
    f_mat.use_nodes = True
    bsdf = next((n for n in f_mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
    if bsdf:
        bsdf.inputs["Base Color"].default_value = (0.20, 0.22, 0.26, 1.0)
        bsdf.inputs["Roughness"].default_value = 0.92
    floor.data.materials.append(f_mat)


def render_four_angles(out_dir: Path, prefix: str, resolution: int = 512) -> list[str]:
    out_dir.mkdir(parents=True, exist_ok=True)
    scene = bpy.context.scene
    _setup_lighting_and_world()

    # Hide Collision collection during visual render
    col_layer = bpy.context.view_layer.layer_collection.children.get("Collision")
    if col_layer:
        col_layer.exclude = True

    objs = _asset_meshes()
    pts: list[Vector] = []
    for o in objs:
        mw = o.matrix_world
        pts.extend(mw @ Vector(c) for c in o.bound_box)
    if not pts:
        center = Vector((0, 0, 0.5))
        radius = 1.0
    else:
        b_min = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
        b_max = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
        center = (b_min + b_max) * 0.5
        radius = max((b_max - b_min).length * 0.5, 0.5)

    cam_data = bpy.data.cameras.new("RADK_QA_Cam")
    cam_data.lens = 45
    cam_obj = bpy.data.objects.new("RADK_QA_Cam", cam_data)
    scene.collection.objects.link(cam_obj)
    scene.camera = cam_obj

    scene.render.resolution_x = resolution
    scene.render.resolution_y = resolution
    scene.render.image_settings.file_format = "PNG"

    dist = radius * 2.8
    angles = [
        ("front_34", Vector((0.75, -0.85, 0.55))),
        ("back_34", Vector((-0.75, 0.85, 0.55))),
        ("side_right", Vector((1.0, 0.0, 0.35))),
        ("top_iso", Vector((0.45, -0.45, 1.15))),
    ]

    rendered: list[str] = []
    for label, dir_vec in angles:
        cam_obj.location = center + dir_vec.normalized() * dist
        direction = center - cam_obj.location
        cam_obj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
        out_path = out_dir / f"{prefix}_{label}.png"
        scene.render.filepath = str(out_path)
        bpy.ops.render.render(write_still=True)
        rendered.append(str(out_path))

    bpy.data.objects.remove(cam_obj, do_unlink=True)
    if col_layer:
        col_layer.exclude = False
    return rendered
