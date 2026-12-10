"""Reusable bmesh & Blender 5.1 stylized modeling helpers."""

from __future__ import annotations

import json
import math
from typing import Any

import bmesh
import bpy
from mathutils import Matrix, Vector


def clear_scene() -> None:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    for col_name in ("Asset", "Collision"):
        if col_name not in bpy.data.collections:
            col = bpy.data.collections.new(col_name)
            bpy.context.scene.collection.children.link(col)


def get_collection(name: str) -> bpy.types.Collection:
    if name in bpy.data.collections:
        return bpy.data.collections[name]
    col = bpy.data.collections.new(name)
    bpy.context.scene.collection.children.link(col)
    return col


def link_to_collection(obj: bpy.types.Object, col_name: str) -> None:
    col = get_collection(col_name)
    for c in list(obj.users_collection):
        c.objects.unlink(obj)
    col.objects.link(obj)


def ensure_material(
    name: str,
    base_color: tuple[float, float, float, float],
    roughness: float = 0.65,
    metallic: float = 0.0,
    emission_color: tuple[float, float, float, float] | None = None,
    emission_strength: float = 0.0,
) -> bpy.types.Material:
    mat = bpy.data.materials.get(name) or bpy.data.materials.new(name=name)
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = next((n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"), None)
    if bsdf is None:
        nt.nodes.clear()
        bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
        out = nt.nodes.new("ShaderNodeOutputMaterial")
        nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    bsdf.inputs["Base Color"].default_value = base_color
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = metallic
    if emission_color is not None and "Emission Color" in bsdf.inputs:
        bsdf.inputs["Emission Color"].default_value = emission_color
        bsdf.inputs["Emission Strength"].default_value = emission_strength
    return mat


def register_palette(palette: dict[str, tuple[float, float, float, float]]) -> None:
    bpy.context.scene["radk_palette"] = json.dumps({k: list(v) for k, v in palette.items()})


def ensure_clean_uvs(obj: bpy.types.Object) -> None:
    if obj.type != "MESH" or len(obj.data.polygons) == 0:
        return
    if not obj.data.uv_layers:
        obj.data.uv_layers.new(name="UVMap")
    bpy.ops.object.select_all(action="DESELECT")
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=math.radians(66.0), island_margin=0.03)
    bpy.ops.object.mode_set(mode="OBJECT")


def create_mesh_object(name: str, bm: bmesh.types.BMesh, col_name: str = "Asset", mat: bpy.types.Material | None = None) -> bpy.types.Object:
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    link_to_collection(obj, col_name)
    if mat is not None:
        obj.data.materials.append(mat)
    return obj


def add_beveled_box(
    name: str,
    size: tuple[float, float, float],
    center: tuple[float, float, float] = (0.0, 0.0, 0.0),
    bevel_width: float = 0.02,
    mat: bpy.types.Material | None = None,
    col_name: str = "Asset",
) -> bpy.types.Object:
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=Vector(size), verts=bm.verts)
    if bevel_width > 0:
        bmesh.ops.bevel(bm, geom=list(bm.edges), offset=bevel_width, segments=2, affect="EDGES")
    bmesh.ops.translate(bm, vec=Vector(center), verts=bm.verts)
    obj = create_mesh_object(name, bm, col_name=col_name, mat=mat)
    ensure_clean_uvs(obj)
    return obj


def add_tapered_prism(
    name: str,
    segments: int,
    radius_bottom: float,
    radius_top: float,
    height: float,
    center_bottom: tuple[float, float, float] = (0.0, 0.0, 0.0),
    mat: bpy.types.Material | None = None,
    col_name: str = "Asset",
) -> bpy.types.Object:
    bm = bmesh.new()
    bmesh.ops.create_cone(
        bm,
        cap_ends=True,
        cap_tris=False,
        segments=segments,
        radius1=radius_bottom,
        radius2=radius_top,
        depth=height,
    )
    bmesh.ops.translate(bm, vec=Vector((center_bottom[0], center_bottom[1], center_bottom[2] + height * 0.5)), verts=bm.verts)
    obj = create_mesh_object(name, bm, col_name=col_name, mat=mat)
    ensure_clean_uvs(obj)
    return obj


def build_collision_proxy(visual_objs: list[bpy.types.Object], name: str = "UCX_Collision") -> bpy.types.Object:
    bm = bmesh.new()
    for obj in visual_objs:
        if obj.type != "MESH":
            continue
        mw = obj.matrix_world
        verts = [mw @ Vector(c) for c in obj.bound_box]
        b_min = Vector((min(v.x for v in verts), min(v.y for v in verts), min(v.z for v in verts)))
        b_max = Vector((max(v.x for v in verts), max(v.y for v in verts), max(v.z for v in verts)))
        size = b_max - b_min
        center = (b_min + b_max) * 0.5
        ret = bmesh.ops.create_cube(bm, size=1.0)
        c_verts = ret["verts"]
        bmesh.ops.scale(bm, vec=size, verts=c_verts)
        bmesh.ops.translate(bm, vec=center, verts=c_verts)
    bmesh.ops.convex_hull(bm, input=list(bm.verts))
    col_mat = ensure_material("RADK_CollisionProxy", (0.2, 0.8, 1.0, 0.35), roughness=0.9)
    return create_mesh_object(name, bm, col_name="Collision", mat=col_mat)


def set_smooth_shading(obj: bpy.types.Object, smooth: bool = True) -> None:
    if obj.type != "MESH" or not obj.data.polygons:
        return
    obj.data.polygons.foreach_set("use_smooth", [smooth] * len(obj.data.polygons))
    obj.data.update()


def add_lathe_profile(
    name: str,
    profile_rz: list[tuple[float, float]],
    segments: int = 12,
    center_bottom: tuple[float, float, float] = (0.0, 0.0, 0.0),
    mat: bpy.types.Material | None = None,
    col_name: str = "Asset",
    smooth: bool = False,
) -> bpy.types.Object:
    """Revolve a (radius, z) profile around Z axis into a closed solid."""
    bm = bmesh.new()
    rings: list[list[bmesh.types.BMVert]] = []
    cx, cy, cz = center_bottom
    for r, z in profile_rz:
        ring = []
        for i in range(segments):
            ang = (2.0 * math.pi * i) / segments
            ring.append(bm.verts.new((cx + r * math.cos(ang), cy + r * math.sin(ang), cz + z)))
        rings.append(ring)

    for r_idx in range(len(rings) - 1):
        r0, r1 = rings[r_idx], rings[r_idx + 1]
        for i in range(segments):
            ni = (i + 1) % segments
            bm.faces.new((r0[i], r0[ni], r1[ni], r1[i]))

    if profile_rz[0][0] > 1e-4:
        bm.faces.new(list(reversed(rings[0])))
    if profile_rz[-1][0] > 1e-4:
        bm.faces.new(rings[-1])

    obj = create_mesh_object(name, bm, col_name=col_name, mat=mat)
    set_smooth_shading(obj, smooth=smooth)
    ensure_clean_uvs(obj)
    return obj


def add_swept_tube(
    name: str,
    points_xyz: list[tuple[float, float, float]],
    radii: list[float] | float,
    segments: int = 8,
    mat: bpy.types.Material | None = None,
    col_name: str = "Asset",
    smooth: bool = True,
) -> bpy.types.Object:
    """Sweep a polygonal cross-section along a 3D polyline with optional radius taper."""
    bm = bmesh.new()
    pts = [Vector(p) for p in points_xyz]
    rad_list = [radii] * len(pts) if isinstance(radii, (int, float)) else list(radii)

    rings: list[list[bmesh.types.BMVert]] = []
    for idx, p in enumerate(pts):
        if idx == 0:
            tangent = (pts[1] - pts[0]).normalized()
        elif idx == len(pts) - 1:
            tangent = (pts[-1] - pts[-2]).normalized()
        else:
            tangent = (pts[idx + 1] - pts[idx - 1]).normalized()
        up = Vector((0, 0, 1)) if abs(tangent.z) < 0.9 else Vector((0, 1, 0))
        binorm = tangent.cross(up).normalized()
        norm = binorm.cross(tangent).normalized()
        r = rad_list[idx]
        ring = []
        for s in range(segments):
            ang = (2.0 * math.pi * s) / segments
            offset = (binorm * math.cos(ang) + norm * math.sin(ang)) * r
            ring.append(bm.verts.new(p + offset))
        rings.append(ring)

    for r_idx in range(len(rings) - 1):
        r0, r1 = rings[r_idx], rings[r_idx + 1]
        for i in range(segments):
            ni = (i + 1) % segments
            bm.faces.new((r0[i], r0[ni], r1[ni], r1[i]))

    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])
    obj = create_mesh_object(name, bm, col_name=col_name, mat=mat)
    set_smooth_shading(obj, smooth=smooth)
    ensure_clean_uvs(obj)
    return obj
